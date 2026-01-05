import os
import json
import logging
import secrets
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List, Union
from dataclasses import dataclass, asdict
from contextlib import contextmanager

from pydantic_ai.messages import ModelMessagesTypeAdapter
from src.types.types import QueryAnalysis
from src.agent.state import ConversationState


LOG_DIR = Path(os.getenv('LOGS_DIRECTORY', 'logs'))
LOG_DIR.mkdir(exist_ok=True)

# Configure standard Python logging (completely silent - no console output)
logging.basicConfig(level=logging.CRITICAL, handlers=[logging.NullHandler()])
logger = logging.getLogger(__name__)

# Disable all external library logging to console
for name in ['urllib3', 'backoff', 'chromadb', 'httpx']:
    logging.getLogger(name).setLevel(logging.CRITICAL)
    logging.getLogger(name).addHandler(logging.NullHandler())


@dataclass
class LogEntry:
    """Base log entry structure"""
    timestamp: datetime
    session_id: str
    entry_type: str
    data: Dict[str, Any]


@dataclass
class AgentLogEntry(LogEntry):
    """Log entry for agent interactions"""
    agent_name: str
    model_name: str
    provider: str
    system_prompt: str
    tools: List[str]
    messages: List[Dict]
    source: str
    conversation_state: Optional[Dict] = None
    query_analysis: Optional[Dict] = None
    performance: Optional[Dict] = None
    error: Optional[str] = None


@dataclass
class ToolLogEntry(LogEntry):
    """Log entry for tool executions"""
    tool_name: str
    args: Dict[str, Any]
    result: Any
    execution_time: float
    success: bool
    error: Optional[str] = None


@dataclass
class StateLogEntry(LogEntry):
    """Log entry for conversation state changes"""
    previous_state: Optional[Dict]
    new_state: Dict
    change_reason: str


class CodePulseLogger:
    """Comprehensive logging system for CodePulse agent"""

    def __init__(self, log_dir: Optional[Path] = None):
        self.log_dir = log_dir or LOG_DIR
        self.log_dir.mkdir(exist_ok=True)
        self.session_id = secrets.token_hex(8)
        self._active_interactions = {}

    @contextmanager
    def log_interaction(self, agent, question: str, source: str = "user"):
        """Context manager for logging complete agent interactions"""
        interaction_id = secrets.token_hex(4)
        start_time = time.time()

        try:
            # Log interaction start
            self._log_interaction_start(agent, question, interaction_id, source)

            yield interaction_id

        except Exception as e:
            # Log error
            self._log_error(agent, str(e), interaction_id)
            raise
        finally:
            # Log interaction end with performance metrics
            duration = time.time() - start_time
            self._log_interaction_end(agent, interaction_id, duration)

    def log_agent_response(self, agent, messages, conversation_state: Optional[ConversationState] = None,
                          query_analysis: Optional[QueryAnalysis] = None, source: str = "user",
                          performance: Optional[Dict] = None) -> Path:
        """Log a complete agent interaction response"""

        # Extract agent information
        tools = []
        if hasattr(agent, 'agent') and hasattr(agent.agent, 'tools'):
            tools = [tool.__name__ if hasattr(tool, '__name__') else str(tool) for tool in agent.agent.tools]

        # Convert messages to dict
        dict_messages = ModelMessagesTypeAdapter.dump_python(messages) if messages else []

        # Convert state and analysis to dict
        state_dict = asdict(conversation_state) if conversation_state else None
        analysis_dict = asdict(query_analysis) if query_analysis else None

        # Create log entry
        entry = AgentLogEntry(
            timestamp=datetime.now(),
            session_id=self.session_id,
            entry_type="agent_response",
            agent_name=getattr(agent, 'agent', agent).name if hasattr(getattr(agent, 'agent', agent), 'name') else "codepulse",
            model_name=getattr(agent, 'agent', agent).model.model_name if hasattr(getattr(agent, 'agent', agent), 'model') else "unknown",
            provider=getattr(agent, 'agent', agent).model.system if hasattr(getattr(agent, 'agent', agent), 'model') else "unknown",
            system_prompt=getattr(agent, 'agent', agent)._instructions if hasattr(getattr(agent, 'agent', agent), '_instructions') else "",
            tools=tools,
            messages=dict_messages,
            source=source,
            conversation_state=state_dict,
            query_analysis=analysis_dict,
            performance=performance,
            data={}  # Additional data can be added here
        )

        return self._write_log_entry(entry)

    def log_tool_execution(self, tool_name: str, args: Dict[str, Any], result: Any,
                          execution_time: float, success: bool, error: Optional[str] = None) -> Path:
        """Log tool execution details"""

        entry = ToolLogEntry(
            timestamp=datetime.now(),
            session_id=self.session_id,
            entry_type="tool_execution",
            tool_name=tool_name,
            args=args,
            result=result,
            execution_time=execution_time,
            success=success,
            error=error,
            data={}
        )

        return self._write_log_entry(entry)

    def log_state_change(self, previous_state: Optional[ConversationState],
                        new_state: ConversationState, change_reason: str) -> Path:
        """Log conversation state changes"""

        entry = StateLogEntry(
            timestamp=datetime.now(),
            session_id=self.session_id,
            entry_type="state_change",
            previous_state=asdict(previous_state) if previous_state else None,
            new_state=asdict(new_state),
            change_reason=change_reason,
            data={}
        )

        return self._write_log_entry(entry)

    def log_error(self, agent, error: str, context: Optional[Dict] = None) -> Path:
        """Log errors with context"""

        entry = LogEntry(
            timestamp=datetime.now(),
            session_id=self.session_id,
            entry_type="error",
            data={
                "agent_name": getattr(agent, 'agent', agent).name if hasattr(getattr(agent, 'agent', agent), 'name') else "unknown",
                "error": error,
                "context": context or {}
            }
        )

        return self._write_log_entry(entry)

    def _log_interaction_start(self, agent, question: str, interaction_id: str, source: str):
        """Log the start of an interaction"""
        entry = LogEntry(
            timestamp=datetime.now(),
            session_id=self.session_id,
            entry_type="interaction_start",
            data={
                "interaction_id": interaction_id,
                "agent_name": getattr(agent, 'agent', agent).name if hasattr(getattr(agent, 'agent', agent), 'name') else "codepulse",
                "question": question,
                "source": source
            }
        )
        self._active_interactions[interaction_id] = entry
        self._write_log_entry(entry)

    def _log_interaction_end(self, agent, interaction_id: str, duration: float):
        """Log the end of an interaction with performance metrics"""
        if interaction_id in self._active_interactions:
            entry = LogEntry(
                timestamp=datetime.now(),
                session_id=self.session_id,
                entry_type="interaction_end",
                data={
                    "interaction_id": interaction_id,
                    "duration": duration,
                    "agent_name": getattr(agent, 'agent', agent).name if hasattr(getattr(agent, 'agent', agent), 'name') else "codepulse"
                }
            )
            self._write_log_entry(entry)
            del self._active_interactions[interaction_id]

    def _log_error(self, agent, error: str, interaction_id: Optional[str] = None):
        """Log errors during interactions"""
        entry = LogEntry(
            timestamp=datetime.now(),
            session_id=self.session_id,
            entry_type="interaction_error",
            data={
                "interaction_id": interaction_id,
                "agent_name": getattr(agent, 'agent', agent).name if hasattr(getattr(agent, 'agent', agent), 'name') else "codepulse",
                "error": error
            }
        )
        self._write_log_entry(entry)

    def _write_log_entry(self, entry: Union[LogEntry, AgentLogEntry, ToolLogEntry, StateLogEntry]) -> Path:
        """Write log entry to file"""
        # Create filename with timestamp and random suffix
        ts_str = entry.timestamp.strftime("%Y%m%d_%H%M%S")
        rand_hex = secrets.token_hex(3)
        entry_type = entry.entry_type.replace("_", "-")

        filename = f"{entry_type}_{ts_str}_{rand_hex}.json"
        filepath = self.log_dir / filename

        # Convert entry to dict
        entry_dict = asdict(entry)

        # Write to file
        with filepath.open("w", encoding="utf-8") as f_out:
            json.dump(entry_dict, f_out, indent=2, default=self._json_serializer)

        return filepath

    @staticmethod
    def _json_serializer(obj):
        """JSON serializer for custom objects"""
        if isinstance(obj, datetime):
            return obj.isoformat()
        if hasattr(obj, '__dict__'):
            return obj.__dict__
        raise TypeError(f"Type {type(obj)} not serializable")

    def get_session_logs(self, session_id: Optional[str] = None) -> List[Path]:
        """Get all log files for a session"""
        session = session_id or self.session_id
        return list(self.log_dir.glob(f"*.json"))

    def search_logs(self, entry_type: Optional[str] = None, agent_name: Optional[str] = None,
                   start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> List[Dict]:
        """Search and filter log entries"""
        results = []

        for log_file in self.log_dir.glob("*.json"):
            try:
                with log_file.open('r', encoding='utf-8') as f:
                    entry = json.load(f)

                # Apply filters
                if entry_type and entry.get('entry_type') != entry_type:
                    continue
                if agent_name and entry.get('agent_name') != agent_name:
                    continue

                entry_timestamp = datetime.fromisoformat(entry['timestamp'])
                if start_date and entry_timestamp < start_date:
                    continue
                if end_date and entry_timestamp > end_date:
                    continue

                results.append(entry)

            except (json.JSONDecodeError, KeyError, ValueError) as e:
                logger.warning(f"Error reading log file {log_file}: {e}")
                continue

        return sorted(results, key=lambda x: x['timestamp'], reverse=True)


# Global logger instance
codepulse_logger = CodePulseLogger()


# Backward compatibility functions
def log_entry(agent, messages, source="user"):
    """Backward compatibility function"""
    return codepulse_logger.log_agent_response(agent, messages, source=source)


def log_interaction_to_file(agent, messages, source='user'):
    """Backward compatibility function"""
    return codepulse_logger.log_agent_response(agent, messages, source=source)


def serializer(obj):
    """Backward compatibility function"""
    return CodePulseLogger._json_serializer(obj)
