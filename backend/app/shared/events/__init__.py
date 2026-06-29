"""
Event backbone — EventBus protocol and EventEnvelope.

The EventBus is the integration backbone between bounded contexts
(architecture.md §6, ADR-0002). This package defines the protocol
(interface) and the standard envelope; the implementation lives in
infrastructure/events/.

Architecture note (ADR-0002):
  Milestone 1.x — in-process dispatcher (synchronous, zero infrastructure).
  Cloud stage   — swap the InProcessEventBus for a BrokerEventBus
                  by changing the binding in the DI container.
  MODULE CODE DOES NOT CHANGE when the transport swaps.
"""

from app.shared.events.bus import EventBus, EventHandler, EventSubscription
from app.shared.events.envelope import IntegrationEvent

__all__ = [
    "EventBus",
    "EventHandler",
    "EventSubscription",
    "IntegrationEvent",
]
