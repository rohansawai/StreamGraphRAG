"""
Hash utility functions for L₀-sampler implementation.
"""

import random
from typing import Tuple


class TwoWiseIndependentHash:
    """
    Implements a 2-wise independent hash function family.
    
    Hash function: h(x) = (a * x + b) % p
    where a, b are random coefficients and p is a large prime.
    """
    
    def __init__(self, prime: int = 2147483647, seed: int = None) -> None:
        """
        Initialize hash function with random coefficients.
        
        Args:
            prime: Large prime number for modulo (default: 2^31 - 1)
            seed: Optional seed for reproducibility
        """
        self.prime = prime
        self.rng = random.Random(seed)
        
        # Generate random coefficients a and b
        # a must be non-zero
        self.a = self.rng.randint(1, prime - 1)
        self.b = self.rng.randint(0, prime - 1)
    
    def hash(self, value: int) -> int:
        """
        Hash an integer value.
        
        Args:
            value: Integer to hash
            
        Returns:
            Hash value in range [0, prime-1]
        """
        # Handle negative values
        value = value % self.prime
        return (self.a * value + self.b) % self.prime
    
    def hash_string(self, s: str) -> int:
        """
        Hash a string by converting to integer first.
        
        Args:
            s: String to hash
            
        Returns:
            Hash value
        """
        # Simple string to int conversion (can be improved with better hash)
        str_hash = hash(s)
        # Convert to positive integer
        str_hash = str_hash % (2**31)
        return self.hash(str_hash)
    
    def hash_tuple(self, t: Tuple[str, str]) -> int:
        """
        Hash a tuple of strings.
        
        Args:
            t: Tuple of two strings
            
        Returns:
            Hash value
        """
        # Combine tuple elements into single hash
        combined = hash(t) % (2**31)
        return self.hash(combined)
    
    def __repr__(self) -> str:
        """String representation of hash function."""
        return f"TwoWiseIndependentHash(a={self.a}, b={self.b}, p={self.prime})"

