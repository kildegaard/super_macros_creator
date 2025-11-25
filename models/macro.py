"""Macro data model."""
from typing import List, Dict, Any, Optional
from datetime import datetime


class Macro:
    """Represents a macro with actions and configuration."""
    
    def __init__(self, name: str, actions: Optional[List[Dict[str, Any]]] = None, 
                 config: Optional[Dict[str, Any]] = None):
        self.name = name
        self.actions = actions or []
        self.config = config or {
            'loop_count': 1,
            'time_limit_minutes': None,
            'hotkey_start': 'f9',
            'hotkey_pause': 'f10',
            'hotkey_stop': 'f11'
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert macro to dictionary for JSON serialization."""
        return {
            'name': self.name,
            'actions': self.actions,
            'config': self.config
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Macro':
        """Create macro from dictionary."""
        return cls(
            name=data.get('name', ''),
            actions=data.get('actions', []),
            config=data.get('config', {})
        )
    
    def add_action(self, action_type: str, **kwargs):
        """Add an action to the macro."""
        action = {
            'type': action_type,
            'timestamp': kwargs.get('timestamp', 0.0),
            **kwargs
        }
        self.actions.append(action)
    
    def get_action_types(self) -> List[str]:
        """Get list of action types in this macro."""
        return [action.get('type') for action in self.actions if 'type' in action]

