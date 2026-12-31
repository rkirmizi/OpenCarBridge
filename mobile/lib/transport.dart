enum TransportKind { none, localBle, remoteHttps }

enum TransportState { disconnected, connected, stale, revoked }

class LocalPairingPolicy {
  const LocalPairingPolicy({this.sessionNonceRequired = true});

  final bool sessionNonceRequired;

  bool acceptsNonce(String nonce, Set<String> seenNounces) {
    if (sessionNonceRequired && nonce.trim().isEmpty) {
      return false;
    }
    return !seenNounces.contains(nonce);
  }

  bool allowsActuation({
    required bool capabilityValidated,
    required bool actuationEnabled,
  }) {
    return capabilityValidated && actuationEnabled;
  }
}

class TransportSnapshot {
  const TransportSnapshot({
    required this.kind,
    required this.state,
  });

  final TransportKind kind;
  final TransportState state;
}
