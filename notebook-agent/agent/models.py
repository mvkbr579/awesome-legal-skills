from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Optional


@dataclass
class Offer:
    title: str
    url: str = ""
    store: str = ""
    price_pix: Optional[float] = None      # preco confirmado no Pix
    price_list: Optional[float] = None     # preco "a vista"/cartao quando o Pix nao aparece
    condition: str = "desconhecido"        # novo | recondicionado | desconhecido
    cpu: str = ""
    cpu_tier: Optional[int] = None         # 5, 7, 9
    cpu_vendor: str = ""                   # intel | amd | outro
    ram_gb: Optional[int] = None
    ssd_gb: Optional[int] = None
    screen_in: Optional[float] = None
    os: str = ""
    ram_upgradable: Optional[bool] = None
    usbc: Optional[bool] = None
    keyboard_abnt2: Optional[bool] = None
    delivery_by: Optional[str] = None      # ISO date
    raw_text: str = ""
    notes: list = field(default_factory=list)
    verified: bool = False                 # True so se alguem confirmou na pagina viva
    observed: str = ""                     # data/origem da observacao

    def to_dict(self):
        return asdict(self)
