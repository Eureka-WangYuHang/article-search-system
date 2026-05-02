import os
from typing import Optional, List, Dict, Any, Union
from dotenv import load_dotenv

load_dotenv()


class LLMConfig:
    API_BASE_URL: str = os.getenv("API_BASE_URL", "https://api.openai.com/v1")
    API_KEY: str = os.getenv("API_KEY", "")
    MODEL_NAME: str = os.getenv("MODEL_NAME", "gpt-4o-mini")
    API_TYPE: str = os.getenv("API_TYPE", "openai")
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "4096"))
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.1"))
    TIMEOUT: int = int(os.getenv("TIMEOUT", "120"))

    @classmethod
    def to_dict(cls) -> Dict[str, Any]:
        return {
            "api_base_url": cls.API_BASE_URL,
            "api_key": cls.API_KEY,
            "model_name": cls.MODEL_NAME,
            "api_type": cls.API_TYPE,
            "max_tokens": cls.MAX_TOKENS,
            "temperature": cls.TEMPERATURE,
            "timeout": cls.TIMEOUT,
        }


class BaseLLM:
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        api_base_url: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 4096,
        timeout: int = 120,
        **kwargs
    ):
        self.api_key = api_key or LLMConfig.API_KEY
        self.model_name = model_name or LLMConfig.MODEL_NAME
        self.api_base_url = api_base_url or LLMConfig.API_BASE_URL
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.extra_params = kwargs

    def invoke(self, prompt: str) -> Any:
        raise NotImplementedError("Subclasses must implement invoke method")

    def __call__(self, prompt: str) -> Any:
        return self.invoke(prompt)


class OpenAICompatibleLLM(BaseLLM):
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        api_base_url: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 4096,
        timeout: int = 120,
        **kwargs
    ):
        super().__init__(
            api_key=api_key,
            model_name=model_name,
            api_base_url=api_base_url,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout,
            **kwargs
        )
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError(
                "Please install openai package: pip install openai"
            )

        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.api_base_url,
            timeout=self.timeout,
        )

    def invoke(self, prompt: str) -> Any:
        messages = [{"role": "user", "content": prompt}]

        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )

        return response

    def chat(self, messages: List[Dict[str, str]]) -> Any:
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        return response

    def get_response_content(self, prompt: str) -> str:
        response = self.invoke(prompt)
        if hasattr(response, 'choices') and len(response.choices) > 0:
            return response.choices[0].message.content
        return ""


class ClaudeLLM(BaseLLM):
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        api_base_url: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 4096,
        timeout: int = 120,
        **kwargs
    ):
        if model_name is None:
            model_name = "claude-sonnet-4-20250514"
        super().__init__(
            api_key=api_key,
            model_name=model_name,
            api_base_url=api_base_url,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout,
            **kwargs
        )
        try:
            from anthropic import Anthropic
        except ImportError:
            raise ImportError(
                "Please install anthropic package: pip install anthropic"
            )

        self.client = Anthropic(api_key=self.api_key)

    def invoke(self, prompt: str) -> Any:
        response = self.client.messages.create(
            model=self.model_name,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            messages=[{"role": "user", "content": prompt}],
        )
        return response

    def get_response_content(self, prompt: str) -> str:
        response = self.invoke(prompt)
        if hasattr(response, 'content') and len(response.content) > 0:
            return response.content[0].text
        return ""


class LLMFactory:
    _llm_registry: Dict[str, type] = {
        "openai": OpenAICompatibleLLM,
        "azure": OpenAICompatibleLLM,
        "claude": ClaudeLLM,
        "anthropic": ClaudeLLM,
        "default": OpenAICompatibleLLM,
    }

    @classmethod
    def register_llm(cls, name: str, llm_class: type):
        cls._llm_registry[name] = llm_class

    @classmethod
    def create_llm(
        cls,
        api_type: Optional[str] = None,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        api_base_url: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 4096,
        timeout: int = 120,
        **kwargs
    ) -> BaseLLM:
        api_type = api_type or LLMConfig.API_TYPE

        llm_class = cls._llm_registry.get(api_type, cls._llm_registry["default"])

        return llm_class(
            api_key=api_key,
            model_name=model_name,
            api_base_url=api_base_url,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout,
            **kwargs
        )


def get_llm(
    api_type: Optional[str] = None,
    api_key: Optional[str] = None,
    model_name: Optional[str] = None,
    api_base_url: Optional[str] = None,
    temperature: float = 0.1,
    max_tokens: int = 4096,
    timeout: int = 120,
    **kwargs
) -> BaseLLM:
    return LLMFactory.create_llm(
        api_type=api_type,
        api_key=api_key,
        model_name=model_name,
        api_base_url=api_base_url,
        temperature=temperature,
        max_tokens=max_tokens,
        timeout=timeout,
        **kwargs
    )


class StreamingLLM(OpenAICompatibleLLM):
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        api_base_url: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 4096,
        timeout: int = 120,
        stream_callback=None,
        **kwargs
    ):
        super().__init__(
            api_key=api_key,
            model_name=model_name,
            api_base_url=api_base_url,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout,
            **kwargs
        )
        self.stream_callback = stream_callback

    def invoke(self, prompt: str) -> Any:
        messages = [{"role": "user", "content": prompt}]

        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            stream=True,
        )

        full_content = ""
        for chunk in response:
            if hasattr(chunk, 'choices') and len(chunk.choices) > 0:
                delta = chunk.choices[0].delta
                if hasattr(delta, 'content') and delta.content:
                    content = delta.content
                    full_content += content
                    if self.stream_callback:
                        self.stream_callback(content)

        class Response:
            def __init__(self, content):
                self.content = content

        return Response(full_content)
