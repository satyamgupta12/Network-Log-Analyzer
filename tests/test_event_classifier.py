from datetime import datetime, timezone

import pytest

from log_analyzer.models import NetworkLog
from log_analyzer.event_classifier import EventClassifier, EventState


@pytest.mark.parametrize(
    "facility, mnemonic, message, expected_state",
    [
        ("LINK", "UPDOWN",
         "Interface GigabitEthernet0/1, changed state to down",
         EventState.DOWN),

        ("LINK", "UPDOWN",
         "Interface GigabitEthernet0/1, changed state to up",
         EventState.UP),

        ("LINEPROTO", "UPDOWN",
         "Line protocol changed state to down",
         EventState.DOWN),

        ("LINEPROTO", "UPDOWN",
         "Line protocol changed state to up",
         EventState.UP),

        ("BGP", "ADJCHANGE",
         "Neighbor 192.168.1.1 Down",
         EventState.DOWN),

        ("BGP", "ADJCHANGE",
         "Neighbor 192.168.1.1 Up",
         EventState.UP),

        ("OSPF", "ADJCHG",
         "Neighbor 10.0.0.2 changed state to DOWN",
         EventState.DOWN),

        ("OSPF", "ADJCHG",
         "Neighbor 10.0.0.2 adjacency restored to FULL",
         EventState.UP),

        ("SEC_LOGIN", "LOGIN_FAILED",
         "Login failed for user admin",
         EventState.FAILURE),

        ("SEC_LOGIN", "LOGIN_SUCCESS",
         "Login successful for user admin",
         EventState.SUCCESS),

        ("SEC", "IPACCESSLOGP",
         "Denied TCP connection from 10.0.0.5",
         EventState.DENIED),

        ("SYS", "CONFIG_I",
         "Configured from console",
         EventState.UNKNOWN),

        ("BGP", "ADJCHANGE",
         "Neighbor configuration updated",
         EventState.UNKNOWN),

        ("SYS", "INFO",
         "Service changed state to down",
         EventState.UNKNOWN),
    ],
)
def test_event_classification(
    facility,
    mnemonic,
    message,
    expected_state,
):
    log = NetworkLog(
        timestamp=datetime(
            2026, 11, 27, 9, 15, 22,
            tzinfo=timezone.utc,
        ),
        hostname="R1",
        facility=facility,
        severity=5,
        mnemonic=mnemonic,
        message=message,
    )

    classifier = EventClassifier()

    result = classifier.classify(log)

    assert result == expected_state