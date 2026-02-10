import re
from typing import Optional
from dataclasses import dataclass, asdict
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

@dataclass
class ParsedEntry:
    raw_input: str
    value: Optional[float]
    unit: Optional[str]
    variable: Optional[str]
    category: str
    subcategory: str
    domain: str
    confidence: float

class SmartDataParser:
    def __init__(self):
        self.patterns = {
            'physics': {
                'position': [
                    (r'^x(?:_([if]))?\s*=?\s*([+-]?\d+\.?\d*)\s*(m|cm|mm|km|ft|in)$', 'position'),
                    (r'^([+-]?\d+\.?\d*)\s*(m|cm|mm|km|ft|in)$', 'position'),
                ],
                'velocity': [
                    (r'^v(?:_([if]))?\s*=?\s*([+-]?\d+\.?\d*)\s*(m/s|km/h|mph)$', 'velocity'),
                ],
                'force': [
                    (r'^F\s*=?\s*([+-]?\d+\.?\d*)\s*(N|kN|lbf)$', 'force'),
                ],
                'mass': [
                    (r'^m\s*=?\s*([+-]?\d+\.?\d*)\s*(kg|g|mg|lb)$', 'mass'),
                ],
                'time': [
                    (r'^t(?:_([if]))?\s*=?\s*([+-]?\d+\.?\d*)\s*(s|ms|min|h|hr)$', 'time'),
                ],
            },
            'chemistry': {
                'pH': [
                    (r'^pH\s*=?\s*([+-]?\d+\.?\d*)$', 'pH'),
                ],
                'molarity': [
                    (r'^([+-]?\d+\.?\d*)\s*(M|mM|μM)$', 'molarity'),
                ],
                'temperature': [
                    (r'^T\s*=?\s*([+-]?\d+\.?\d*)\s*(°C|C|K|°F|F)$', 'temperature'),
                ],
                'volume': [
                    (r'^([+-]?\d+\.?\d*)\s*(L|mL|μL)$', 'volume'),
                ],
            },
            'biology': {
                'concentration': [
                    (r'^([+-]?\d+\.?\d*)\s*(mg/mL|μg/mL|ng/mL)$', 'concentration'),
                ],
                'cell_count': [
                    (r'^([+-]?\d+\.?\d*)\s*(cells/mL|cells)$', 'cell_count'),
                ],
            },
            'finance': {
                'price': [
                    (r'^\$([+-]?\d+\.?\d*)$', 'price'),
                ],
                'percentage': [
                    (r'^([+-]?\d+\.?\d*)%$', 'percentage'),
                ],
            },
        }
    
    def parse(self, input_str: str) -> ParsedEntry:
        input_str = input_str.strip()
        
        for domain, categories in self.patterns.items():
            for category, pattern_list in categories.items():
                for pattern, subcategory in pattern_list:
                    match = re.match(pattern, input_str, re.IGNORECASE)
                    if match:
                        return self._build_entry(input_str, match, domain, category, subcategory)
        
        return ParsedEntry(
            raw_input=input_str, value=None, unit=None, variable=None,
            category='unknown', subcategory='unknown', domain='unknown', confidence=0.0
        )
    
    def _build_entry(self, raw_input, match, domain, category, subcategory):
        groups = match.groups()
        value = None
        unit = None
        variable = None
        
        if len(groups) >= 2:
            if groups[0] in ['i', 'f', None]:
                variable = groups[0]
                value = float(groups[1]) if groups[1] else None
                unit = groups[2] if len(groups) > 2 else None
            else:
                value = float(groups[0]) if groups[0] else None
                unit = groups[1] if len(groups) > 1 else None
        elif len(groups) == 1:
            value = float(groups[0]) if groups[0] else None
        
        return ParsedEntry(
            raw_input=raw_input, value=value, unit=unit, variable=variable,
            category=category, subcategory=subcategory, domain=domain, confidence=1.0
        )

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

parser = SmartDataParser()

class ParseRequest(BaseModel):
    input: str

@app.get("/")
def root():
    return {"status": "running"}

@app.post("/parse")
def parse_input(request: ParseRequest):
    result = parser.parse(request.input)
    return asdict(result)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)