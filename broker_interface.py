from abc import ABC, abstractmethod
from typing import Dict, Any

class BrokerInterface(ABC):
    @abstractmethod
    def place_order(
        self,
        asset: str,
        direction: str,
        amount: float,
        expiry_sec: int,
        entry_price: float | None = None,
    ) -> Dict[str, Any]:
        raise NotImplementedError
      
