import re
from enum import Enum

from log_analyzer.models import NetworkLog


class EventState(str, Enum):
    DOWN = "DOWN"
    UP = "UP"
    FAILURE = "FAILURE"
    SUCCESS = "SUCCESS"
    DENIED = "DENIED"
    UNKNOWN = "UNKNOWN"


class EventClassifier:

    def classify(self, log: NetworkLog) -> EventState:

        facility = log.facility.upper()
        mnemonic = log.mnemonic.upper()
        message = log.message.upper()

        # Interface events
        if facility in {"LINK", "LINEPROTO"}:

            if re.search(r"\bSTATE TO DOWN\b", message):
                return EventState.DOWN

            if re.search(r"\bSTATE TO UP\b", message):
                return EventState.UP

        # BGP events
        elif facility == "BGP":

            if re.search(r"\bNEIGHBOR\s+\S+\s+DOWN\b", message):
                return EventState.DOWN

            if re.search(r"\bNEIGHBOR\s+\S+\s+UP\b", message):
                return EventState.UP

        # OSPF events
        elif facility == "OSPF":

            if re.search(r"\bSTATE TO DOWN\b", message):
                return EventState.DOWN

            if re.search(r"\bRESTORED TO FULL\b", message):
                return EventState.UP

        # Authentication events
        elif facility == "SEC_LOGIN":

            if mnemonic == "LOGIN_FAILED":
                return EventState.FAILURE

            if mnemonic == "LOGIN_SUCCESS":
                return EventState.SUCCESS

        # Firewall events
        elif facility == "SEC":

            if re.match(r"DENIED\b", message):
                return EventState.DENIED

        return EventState.UNKNOWN