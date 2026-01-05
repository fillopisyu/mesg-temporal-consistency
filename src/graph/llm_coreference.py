"""
LLM-based Coreference Resolution for Turkish
=============================================

Uses Gemini/GPT to resolve pro-drop subjects and pronouns in Turkish text.
This is more accurate than rule-based approaches for complex cases.
"""

import os
import json
import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


@dataclass
class ResolvedSentence:
    """A sentence with its resolved subject"""
    index: int
    text: str
    subject: str
    is_explicit: bool  # True if subject was explicit, False if inferred
    confidence: float


class LLMCoreferenceResolver:
    """
    LLM-based coreference resolution for Turkish.
    
    Handles:
    - Pro-drop subject resolution (özne düşmesi)
    - Pronoun resolution (o, onlar, bu, etc.)
    - Null subject inheritance from previous sentences
    """
    
    def __init__(self, provider: str = "openrouter", model: Optional[str] = None):
        """
        Initialize the LLM coreference resolver.
        
        Args:
            provider: "gemini", "openai", or "openrouter"
            model: Model name (default varies by provider)
        """
        self.provider = provider
        
        if provider == "openrouter":
            if not OPENAI_AVAILABLE:
                raise ImportError("openai not installed. Run: pip install openai")
            
            api_key = os.getenv("OPENROUTER_API_KEY")
            if not api_key:
                raise ValueError("OPENROUTER_API_KEY not set in environment")
            
            self.client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=api_key
            )
            self.model_name = model or "google/gemini-2.0-flash-001"
            
        elif provider == "gemini":
            if not GEMINI_AVAILABLE:
                raise ImportError("google-generativeai not installed. Run: pip install google-generativeai")
            
            api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
            if not api_key:
                raise ValueError("GEMINI_API_KEY or GOOGLE_API_KEY not set in environment")
            
            genai.configure(api_key=api_key)
            self.model_name = model or "gemini-2.0-flash-exp"
            self.model = genai.GenerativeModel(self.model_name)
            
        elif provider == "openai":
            if not OPENAI_AVAILABLE:
                raise ImportError("openai not installed. Run: pip install openai")
            
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not set in environment")
            
            self.client = OpenAI(api_key=api_key)
            self.model_name = model or "gpt-4o-mini"
        else:
            raise ValueError(f"Unknown provider: {provider}. Use 'gemini' or 'openai'")
        
        self._cache: Dict[str, Dict] = {}
    
    def resolve(self, text: str, use_cache: bool = True) -> Dict[int, ResolvedSentence]:
        """
        Resolve subjects for all sentences in the text.
        
        Args:
            text: Input Turkish text (multiple sentences)
            use_cache: Whether to use cached results
            
        Returns:
            Dict mapping sentence index to ResolvedSentence
        """
        # Check cache
        cache_key = text.strip()
        if use_cache and cache_key in self._cache:
            return self._cache[cache_key]
        
        # Split into sentences
        sentences = self._split_sentences(text)
        
        if not sentences:
            return {}
        
        # Build prompt
        prompt = self._build_prompt(sentences)
        
        # Call LLM
        try:
            response = self._call_llm(prompt)
            result = self._parse_response(response, sentences)
        except Exception as e:
            print(f"LLM coreference error: {e}")
            # Fallback: return simple heuristic
            result = self._fallback_resolution(sentences)
        
        # Cache result
        if use_cache:
            self._cache[cache_key] = result
        
        return result
    
    def get_subject_for_sentence(self, text: str, sentence_index: int) -> Optional[str]:
        """
        Get the resolved subject for a specific sentence.
        
        Args:
            text: Full text
            sentence_index: 0-based index of the sentence
            
        Returns:
            Resolved subject or None
        """
        results = self.resolve(text)
        if sentence_index in results:
            return results[sentence_index].subject
        return None
    
    def get_all_subjects(self, text: str) -> List[str]:
        """
        Get list of subjects for all sentences in order.
        
        Args:
            text: Input text
            
        Returns:
            List of subjects
        """
        results = self.resolve(text)
        return [results[i].subject for i in sorted(results.keys())]
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        # Handle Turkish sentence endings
        # Split on . ! ? but keep the delimiter
        pattern = r'(?<=[.!?])\s+'
        sentences = re.split(pattern, text.strip())
        
        # Clean up
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences
    
    def _build_prompt(self, sentences: List[str]) -> str:
        """Build the prompt for LLM."""
        numbered = "\n".join([f"{i+1}. {s}" for i, s in enumerate(sentences)])
        
        prompt = f"""Aşağıdaki Türkçe metinde her cümlenin öznesini belirle.

Kurallar:
1. Eğer cümlede açık özne varsa (isim), onu yaz
2. Eğer özne düşürülmüşse (pro-drop), önceki cümlelerden çıkarım yap
3. Eğer zamir varsa (o, onlar, bu), referans verdiği ismi yaz
4. Her cümle için kesinlikle bir özne belirt

Metin:
{numbered}

JSON formatında cevap ver (sadece JSON, başka bir şey yazma):
{{
  "1": {{"subject": "özne", "explicit": true/false}},
  "2": {{"subject": "özne", "explicit": true/false}},
  ...
}}

"explicit" değeri: özne cümlede açıkça yazıyorsa true, çıkarım yapıldıysa false."""

        return prompt
    
    def _call_llm(self, prompt: str) -> str:
        """Call the LLM API."""
        if self.provider == "gemini":
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.1,
                    max_output_tokens=1000
                )
            )
            return response.text
        
        elif self.provider in ("openai", "openrouter"):
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "Sen Türkçe dil bilgisi uzmanısın. Sadece JSON formatında cevap ver."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=1000
            )
            return response.choices[0].message.content
    
    def _parse_response(self, response: str, sentences: List[str]) -> Dict[int, ResolvedSentence]:
        """Parse LLM response into ResolvedSentence objects."""
        result = {}
        
        # Extract JSON from response
        try:
            # Try to find JSON in response
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                data = json.loads(json_match.group())
            else:
                raise ValueError("No JSON found in response")
        except json.JSONDecodeError as e:
            print(f"JSON parse error: {e}")
            print(f"Response was: {response}")
            return self._fallback_resolution(sentences)
        
        # Convert to ResolvedSentence objects
        for i, sentence in enumerate(sentences):
            key = str(i + 1)  # 1-indexed in prompt
            
            if key in data:
                item = data[key]
                subject = item.get("subject", "bilinmiyor")
                explicit = item.get("explicit", False)
            else:
                # Fallback for missing entries
                subject = self._extract_first_noun(sentence) or "bilinmiyor"
                explicit = False
            
            result[i] = ResolvedSentence(
                index=i,
                text=sentence,
                subject=subject,
                is_explicit=explicit,
                confidence=0.9 if explicit else 0.7
            )
        
        return result
    
    def _fallback_resolution(self, sentences: List[str]) -> Dict[int, ResolvedSentence]:
        """Simple fallback when LLM fails."""
        result = {}
        last_subject = None
        
        for i, sentence in enumerate(sentences):
            # Try to extract subject from sentence
            subject = self._extract_first_noun(sentence)
            
            if subject:
                last_subject = subject
                explicit = True
            elif last_subject:
                subject = last_subject
                explicit = False
            else:
                subject = "bilinmiyor"
                explicit = False
            
            result[i] = ResolvedSentence(
                index=i,
                text=sentence,
                subject=subject,
                is_explicit=explicit,
                confidence=0.5  # Low confidence for fallback
            )
        
        return result
    
    def _extract_first_noun(self, sentence: str) -> Optional[str]:
        """Extract likely subject (first capitalized word or proper noun)."""
        words = sentence.split()
        
        # Skip common time words and conjunctions that aren't subjects
        skip_words = {
            # Time words
            'sonra', 'önce', 'daha', 'şimdi', 'bugün', 'dün', 'yarın',
            'ardından', 'hemen', 'ancak', 'fakat', 'ama', 've', 'ile',
            'bir', 'bu', 'şu', 'o', 'her', 'bazı', 'hiç', 'çok', 'az',
            # More Turkish temporal/conjunctions
            'aynı', 'sonrasında', 'böylece', 'dolayısıyla', 'bunun',
            'onun', 'bunu', 'onu', 'böyle', 'şöyle', 'artık', 'yine',
            'gene', 'tekrar', 'hâlâ', 'hala', 'henüz', 'zaten',
            # Object markers (often start sentences)
            'evliliğini', 'toplantıya', 'okula', 'işe', 'eve',
            # Other common non-subject starters
            'daha', 'en', 'pek', 'gayet', 'oldukça', 'epey',
        }
        
        for word in words:
            clean = word.strip('.,!?;:')
            if clean and clean.lower() not in skip_words:
                # Check if it looks like a proper noun (capitalized)
                if clean[0].isupper() and len(clean) > 1:
                    # Additional check: skip if ends with case suffix
                    case_suffixes = ['ya', 'ye', 'da', 'de', 'dan', 'den', 'ı', 'i', 'u', 'ü']
                    # Only skip if it's likely a case-marked noun (not name)
                    if any(clean.lower().endswith(suf) for suf in case_suffixes) and len(clean) > 5:
                        # Probably a case-marked common noun, not a name
                        continue
                    return clean
        
        return None
    
    def clear_cache(self):
        """Clear the resolution cache."""
        self._cache.clear()


class CachedLLMCoref:
    """
    Wrapper that adds persistent file-based caching to LLM coreference.
    Useful for evaluation to avoid repeated API calls.
    """
    
    def __init__(self, resolver: LLMCoreferenceResolver, cache_file: str = "coref_cache.json"):
        self.resolver = resolver
        self.cache_file = cache_file
        self._file_cache = self._load_cache()
    
    def _load_cache(self) -> Dict:
        """Load cache from file."""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save_cache(self):
        """Save cache to file."""
        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(self._file_cache, f, ensure_ascii=False, indent=2)
    
    def resolve(self, text: str) -> Dict[int, ResolvedSentence]:
        """Resolve with file-based caching."""
        cache_key = text.strip()
        
        if cache_key in self._file_cache:
            # Reconstruct from cache
            cached = self._file_cache[cache_key]
            return {
                int(k): ResolvedSentence(
                    index=int(k),
                    text=v['text'],
                    subject=v['subject'],
                    is_explicit=v['is_explicit'],
                    confidence=v['confidence']
                )
                for k, v in cached.items()
            }
        
        # Call LLM
        result = self.resolver.resolve(text, use_cache=False)
        
        # Store in file cache
        self._file_cache[cache_key] = {
            str(k): {
                'text': v.text,
                'subject': v.subject,
                'is_explicit': v.is_explicit,
                'confidence': v.confidence
            }
            for k, v in result.items()
        }
        self._save_cache()
        
        return result


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def resolve_subjects(text: str, provider: str = "gemini") -> List[str]:
    """
    Quick function to resolve subjects in text.
    
    Args:
        text: Input Turkish text
        provider: "gemini" or "openai"
        
    Returns:
        List of subjects for each sentence
    """
    resolver = LLMCoreferenceResolver(provider=provider)
    return resolver.get_all_subjects(text)


def get_subject_map(text: str, provider: str = "gemini") -> Dict[str, str]:
    """
    Get a mapping from sentence text to subject.
    
    Args:
        text: Input Turkish text
        provider: "gemini" or "openai"
        
    Returns:
        Dict mapping sentence text to subject
    """
    resolver = LLMCoreferenceResolver(provider=provider)
    results = resolver.resolve(text)
    return {v.text: v.subject for v in results.values()}


# ============================================================================
# TEST
# ============================================================================

if __name__ == "__main__":
    # Test the resolver
    test_cases = [
        "Ali doğdu. Sonra konuştu.",
        "Ahmet okula gitti. Ders çalıştı. Eve döndü.",
        "Zeynep ve Mehmet parkta buluştu. Birlikte yürüdüler.",
        "Bebek doğdu. Ağladı. Annesi sevindi.",
        "Ali öldü. Koştu.",  # Inconsistent!
    ]
    
    print("=" * 60)
    print("LLM COREFERENCE RESOLVER TEST")
    print("=" * 60)
    
    try:
        resolver = LLMCoreferenceResolver(provider="gemini")
        
        for text in test_cases:
            print(f"\nMetin: {text}")
            print("-" * 40)
            
            results = resolver.resolve(text)
            
            for idx, resolved in sorted(results.items()):
                explicit_mark = "✓" if resolved.is_explicit else "→"
                print(f"  {idx+1}. \"{resolved.text}\"")
                print(f"     {explicit_mark} Özne: {resolved.subject}")
            
    except Exception as e:
        print(f"Test failed: {e}")
        print("Make sure GEMINI_API_KEY is set in environment")
