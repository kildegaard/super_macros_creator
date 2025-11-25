"""Macro management - CRUD operations."""
import json
import os
from typing import List, Optional, Dict, Any
from pathlib import Path
from models.macro import Macro


class MacroManager:
    """Manages macro storage and CRUD operations."""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.macros_file = self.data_dir / "macros.json"
        self._macros: Dict[str, Macro] = {}
        self.load_macros()
    
    def load_macros(self):
        """Load all macros from JSON file."""
        if not self.macros_file.exists():
            self._macros = {}
            return
        
        try:
            with open(self.macros_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self._macros = {
                    macro_data['name']: Macro.from_dict(macro_data)
                    for macro_data in data.get('macros', [])
                }
        except json.JSONDecodeError as e:
            print(f"Error parsing macros JSON: {e}")
            self._macros = {}
        except KeyError as e:
            print(f"Error loading macro data structure: {e}")
            self._macros = {}
        except Exception as e:
            print(f"Unexpected error loading macros: {e}")
            self._macros = {}
    
    def save_macros(self):
        """Save all macros to JSON file."""
        try:
            data = {
                'macros': [macro.to_dict() for macro in self._macros.values()]
            }
            with open(self.macros_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving macros: {e}")
            return False
    
    def create_macro(self, macro: Macro) -> bool:
        """Create a new macro."""
        if macro.name in self._macros:
            return False  # Macro with this name already exists
        self._macros[macro.name] = macro
        return self.save_macros()
    
    def get_macro(self, name: str) -> Optional[Macro]:
        """Get a macro by name."""
        return self._macros.get(name)
    
    def get_all_macros(self) -> List[Macro]:
        """Get all macros."""
        return list(self._macros.values())
    
    def get_macro_names(self) -> List[str]:
        """Get list of all macro names."""
        return list(self._macros.keys())
    
    def update_macro(self, old_name: str, macro: Macro) -> bool:
        """Update an existing macro."""
        if old_name not in self._macros:
            return False
        
        # If name changed, remove old entry
        if old_name != macro.name:
            del self._macros[old_name]
        
        self._macros[macro.name] = macro
        return self.save_macros()
    
    def delete_macro(self, name: str) -> bool:
        """Delete a macro."""
        if name not in self._macros:
            return False
        del self._macros[name]
        return self.save_macros()
    
    def rename_macro(self, old_name: str, new_name: str) -> bool:
        """Rename a macro."""
        if old_name not in self._macros:
            return False
        if new_name in self._macros:
            return False  # New name already exists
        
        macro = self._macros[old_name]
        macro.name = new_name
        del self._macros[old_name]
        self._macros[new_name] = macro
        return self.save_macros()

