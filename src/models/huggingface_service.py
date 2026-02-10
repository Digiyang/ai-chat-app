"""
Hugging Face AI service integration with streaming support
"""

import os
import shutil
from pathlib import Path
from typing import List, Dict, Generator, Optional
from threading import Thread
import torch
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TextIteratorStreamer,
    pipeline
)
from huggingface_hub import snapshot_download, list_repo_files, scan_cache_dir


class HuggingFaceService:
    """Service for interacting with Hugging Face models locally"""

    def __init__(self, cache_dir: Optional[str] = None):
        """Initialize Hugging Face service

        Args:
            cache_dir: Directory to cache downloaded models. If None, uses default HF cache.
        """
        self.cache_dir = cache_dir or os.path.join(str(Path.home()), ".cache", "huggingface", "hub")
        self.current_model = None
        self.current_tokenizer = None
        self.current_model_name = None

        # Determine device
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"HuggingFace Service initialized. Using device: {self.device}")

    def get_available_models(self) -> List[str]:
        """Get list of locally downloaded Hugging Face models

        Returns:
            List of model names (repo IDs)
        """
        try:
            cache_info = scan_cache_dir()
            models = []

            for repo in cache_info.repos:
                # Extract repo name from repo_id
                models.append(repo.repo_id)

            return sorted(models)
        except Exception as e:
            print(f"Error fetching models: {e}")
            return []

    def load_model(self, model_name: str):
        """Load a model into memory for inference

        Args:
            model_name: HuggingFace model ID (e.g., 'meta-llama/Llama-3.1-8B-Instruct')
        """
        # If model is already loaded, skip
        if self.current_model_name == model_name and self.current_model is not None:
            return

        print(f"Loading model: {model_name}")

        try:
            # Load tokenizer
            self.current_tokenizer = AutoTokenizer.from_pretrained(
                model_name,
                cache_dir=self.cache_dir,
                trust_remote_code=True
            )

            # Load model
            self.current_model = AutoModelForCausalLM.from_pretrained(
                model_name,
                cache_dir=self.cache_dir,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                device_map="auto" if self.device == "cuda" else None,
                trust_remote_code=True,
                low_cpu_mem_usage=True
            )

            if self.device == "cpu":
                self.current_model = self.current_model.to(self.device)

            self.current_model_name = model_name
            print(f"Model loaded successfully: {model_name}")

        except Exception as e:
            print(f"Error loading model {model_name}: {e}")
            raise

    def chat(self, model: str, messages: List[Dict[str, str]],
             stream: bool = False) -> Generator[str, None, None] | str:
        """Send chat messages to model

        Args:
            model: Model name (e.g., 'meta-llama/Llama-3.1-8B-Instruct')
            messages: List of message dicts with 'role' and 'content'
            stream: Whether to stream the response

        Returns:
            Generator yielding response chunks if stream=True, else complete response
        """
        # Load model if not already loaded
        self.load_model(model)

        if stream:
            return self._chat_stream(messages)
        else:
            return self._chat_complete(messages)

    def _chat_stream(self, messages: List[Dict[str, str]]) -> Generator[str, None, None]:
        """Stream chat response

        Args:
            messages: List of message dicts

        Yields:
            Response text chunks
        """
        try:
            # Apply chat template
            prompt = self.current_tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True
            )

            # Tokenize
            inputs = self.current_tokenizer(prompt, return_tensors="pt").to(self.device)

            # Create streamer
            streamer = TextIteratorStreamer(
                self.current_tokenizer,
                skip_prompt=True,
                skip_special_tokens=True
            )

            # Generation kwargs
            generation_kwargs = {
                **inputs,
                "streamer": streamer,
                "max_new_tokens": 2048,
                "temperature": 0.7,
                "do_sample": True,
                "top_p": 0.9,
            }

            # Start generation in separate thread
            thread = Thread(target=self.current_model.generate, kwargs=generation_kwargs)
            thread.start()

            # Yield tokens as they come
            for text in streamer:
                yield text

            thread.join()

        except Exception as e:
            yield f"\n\nError: {str(e)}"

    def _chat_complete(self, messages: List[Dict[str, str]]) -> str:
        """Get complete chat response

        Args:
            messages: List of message dicts

        Returns:
            Complete response text
        """
        try:
            # Apply chat template
            prompt = self.current_tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True
            )

            # Tokenize
            inputs = self.current_tokenizer(prompt, return_tensors="pt").to(self.device)

            # Generate
            with torch.no_grad():
                outputs = self.current_model.generate(
                    **inputs,
                    max_new_tokens=2048,
                    temperature=0.7,
                    do_sample=True,
                    top_p=0.9,
                )

            # Decode
            response = self.current_tokenizer.decode(
                outputs[0][inputs['input_ids'].shape[1]:],
                skip_special_tokens=True
            )

            return response

        except Exception as e:
            return f"Error: {str(e)}"

    def download_model(self, model_name: str, progress_callback=None) -> Generator[Dict, None, None]:
        """Download a model from Hugging Face Hub

        Args:
            model_name: HuggingFace model ID
            progress_callback: Optional callback for progress updates

        Yields:
            Status dictionaries with download progress
        """
        try:
            yield {'status': 'Starting download...', 'completed': 0, 'total': 0}

            # Download model to cache
            snapshot_download(
                repo_id=model_name,
                cache_dir=self.cache_dir,
                resume_download=True,
            )

            yield {'status': 'Download complete', 'completed': 100, 'total': 100}

        except Exception as e:
            yield {'error': str(e)}

    def delete_model(self, model_name: str) -> bool:
        """Delete a model from local cache

        Args:
            model_name: Name of model to delete

        Returns:
            True if successful, False otherwise
        """
        try:
            # Unload model if it's currently loaded
            if self.current_model_name == model_name:
                self.current_model = None
                self.current_tokenizer = None
                self.current_model_name = None
                torch.cuda.empty_cache() if torch.cuda.is_available() else None

            # Find and delete model from cache
            cache_info = scan_cache_dir()

            for repo in cache_info.repos:
                if repo.repo_id == model_name:
                    # Delete the repo directory
                    repo_path = Path(repo.repo_path)
                    if repo_path.exists():
                        shutil.rmtree(repo_path)
                        print(f"Deleted model: {model_name}")
                        return True

            print(f"Model not found in cache: {model_name}")
            return False

        except Exception as e:
            print(f"Error deleting model: {e}")
            return False

    def is_model_available(self, model_name: str) -> bool:
        """Check if a specific model is available locally

        Args:
            model_name: Name of model to check

        Returns:
            True if model is available, False otherwise
        """
        return model_name in self.get_available_models()

    def unload_model(self):
        """Unload currently loaded model from memory"""
        if self.current_model is not None:
            del self.current_model
            del self.current_tokenizer
            self.current_model = None
            self.current_tokenizer = None
            self.current_model_name = None

            # Clear CUDA cache if available
            if torch.cuda.is_available():
                torch.cuda.empty_cache()

            print("Model unloaded from memory")
