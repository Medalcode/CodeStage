"""Sistema de proveedores: registro, validación de contratos y descubrimiento.

Especificación: docs/sdd/15-provider-system.md. Los proveedores se invocan
mediante contratos tipados (INV-2); el registro no conoce internals de adapters.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from codestage.domain.contracts import (
    AudioAnalyzerProtocol,
    AudioProviderProtocol,
    AvatarAnimationProtocol,
    AvatarProviderProtocol,
    CompositorProtocol,
    IDERendererProtocol,
    LipSyncProviderProtocol,
    OutputEncoderProtocol,
    TransitionProtocol,
)
from codestage.domain.errors import CodeStageError

PROTOCOL_BY_KIND: dict[str, type] = {
    "audio": AudioProviderProtocol,
    "audio_analyzer": AudioAnalyzerProtocol,
    "avatar": AvatarProviderProtocol,
    "lipsync": LipSyncProviderProtocol,
    "avatar_animation": AvatarAnimationProtocol,
    "ide": IDERendererProtocol,
    "compositor": CompositorProtocol,
    "transition": TransitionProtocol,
    "encoder": OutputEncoderProtocol,
}


class ProviderError(CodeStageError):
    """Error de registro, validación o selección de proveedores."""


@dataclass(frozen=True)
class ProviderDescriptor:
    provider_id: str
    version: str
    kind: str
    capabilities: list[str] = field(default_factory=list)
    config: dict[str, Any] = field(default_factory=dict)


class ContractValidator:
    """Valida estructuralmente que una instancia cumple el contrato de su kind."""

    def validate(self, descriptor: ProviderDescriptor, instance: Any) -> None:
        protocol = PROTOCOL_BY_KIND.get(descriptor.kind)
        if protocol is None:
            raise ProviderError(
                f"Tipo de proveedor desconocido '{descriptor.kind}'. "
                f"Tipos soportados: {', '.join(sorted(PROTOCOL_BY_KIND))}"
            )
        if not isinstance(instance, protocol):
            raise ProviderError(
                f"Proveedor '{descriptor.provider_id}' no cumple el contrato {protocol.__name__}"
            )


class ProviderRegistry:
    """Registro de proveedores con validación de contrato y descubrimiento por capacidad."""

    def __init__(self, validator: ContractValidator | None = None) -> None:
        self._validator = validator or ContractValidator()
        self._providers: dict[str, tuple[ProviderDescriptor, Any]] = {}

    def register(self, descriptor: ProviderDescriptor, instance: Any) -> None:
        if descriptor.provider_id in self._providers:
            raise ProviderError(f"Proveedor '{descriptor.provider_id}' ya registrado")
        self._validator.validate(descriptor, instance)
        self._providers[descriptor.provider_id] = (descriptor, instance)

    def get(self, provider_id: str) -> Any:
        if provider_id not in self._providers:
            raise ProviderError(f"Proveedor no registrado: '{provider_id}'")
        return self._providers[provider_id][1]

    def descriptor(self, provider_id: str) -> ProviderDescriptor:
        if provider_id not in self._providers:
            raise ProviderError(f"Proveedor no registrado: '{provider_id}'")
        return self._providers[provider_id][0]

    def find_by_capability(self, capability: str) -> list[ProviderDescriptor]:
        return [
            descriptor
            for descriptor, _ in self._providers.values()
            if capability in descriptor.capabilities
        ]

    def registered_ids(self) -> list[str]:
        return list(self._providers)