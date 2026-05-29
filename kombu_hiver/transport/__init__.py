"""Built-in transports."""

from __future__ import annotations

from kombu_hiver.utils.compat import _detect_environment
from kombu_hiver.utils.imports import symbol_by_name


def supports_librabbitmq() -> bool | None:
    """Return true if :pypi:`librabbitmq` can be used."""
    if _detect_environment() == 'default':
        try:
            import librabbitmq  # noqa
        except ImportError:  # pragma: no cover
            pass
        else:                # pragma: no cover
            return True
    return None


TRANSPORT_ALIASES = {
    'amqp': 'kombu_hiver.transport.pyamqp:Transport',
    'amqps': 'kombu_hiver.transport.pyamqp:SSLTransport',
    'pyamqp': 'kombu_hiver.transport.pyamqp:Transport',
    'librabbitmq': 'kombu_hiver.transport.librabbitmq:Transport',
    'confluentkafka': 'kombu_hiver.transport.confluentkafka:Transport',
    'kafka': 'kombu_hiver.transport.confluentkafka:Transport',
    'memory': 'kombu_hiver.transport.memory:Transport',
    'redis': 'kombu_hiver.transport.redis:Transport',
    'rediss': 'kombu_hiver.transport.redis:Transport',
    'SQS': 'kombu_hiver.transport.SQS:Transport',
    'sqs': 'kombu_hiver.transport.SQS:Transport',
    'mongodb': 'kombu_hiver.transport.mongodb:Transport',
    'zookeeper': 'kombu_hiver.transport.zookeeper:Transport',
    'sqlalchemy': 'kombu_hiver.transport.sqlalchemy:Transport',
    'sqla': 'kombu_hiver.transport.sqlalchemy:Transport',
    'SLMQ': 'kombu_hiver.transport.SLMQ.Transport',
    'slmq': 'kombu_hiver.transport.SLMQ.Transport',
    'filesystem': 'kombu_hiver.transport.filesystem:Transport',
    'qpid': 'kombu_hiver.transport.qpid:Transport',
    'sentinel': 'kombu_hiver.transport.redis:SentinelTransport',
    'consul': 'kombu_hiver.transport.consul:Transport',
    'etcd': 'kombu_hiver.transport.etcd:Transport',
    'azurestoragequeues': 'kombu_hiver.transport.azurestoragequeues:Transport',
    'azureservicebus': 'kombu_hiver.transport.azureservicebus:Transport',
    'pyro': 'kombu_hiver.transport.pyro:Transport',
    'gcpubsub': 'kombu_hiver.transport.gcpubsub:Transport',
}

_transport_cache = {}


def resolve_transport(transport: str | None = None) -> str | None:
    """Get transport by name.

    Arguments:
    ---------
        transport (Union[str, type]): This can be either
            an actual transport class, or the fully qualified
            path to a transport class, or the alias of a transport.
    """
    if isinstance(transport, str):
        try:
            transport = TRANSPORT_ALIASES[transport]
        except KeyError:
            if '.' not in transport and ':' not in transport:
                from kombu_hiver.utils.text import fmatch_best
                alt = fmatch_best(transport, TRANSPORT_ALIASES)
                if alt:
                    raise KeyError(
                        'No such transport: {}.  Did you mean {}?'.format(
                            transport, alt))
                raise KeyError(f'No such transport: {transport}')
        else:
            if callable(transport):
                transport = transport()
        return symbol_by_name(transport)
    return transport


def get_transport_cls(transport: str | None = None) -> str | None:
    """Get transport class by name.

    The transport string is the full path to a transport class, e.g.::

        "kombu_hiver.transport.pyamqp:Transport"

    If the name does not include `"."` (is not fully qualified),
    the alias table will be consulted.
    """
    if transport not in _transport_cache:
        _transport_cache[transport] = resolve_transport(transport)
    return _transport_cache[transport]
