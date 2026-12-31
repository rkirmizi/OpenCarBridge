import 'package:flutter_test/flutter_test.dart';
import 'package:opencarbridge_mobile/main.dart';
import 'package:opencarbridge_mobile/transport.dart';

void main() {
  test('transport policy rejects empty/reused nonces and actuation', () {
    const policy = LocalPairingPolicy();
    expect(policy.acceptsNonce('', {'one'}), isFalse);
    expect(policy.acceptsNonce('one', {'one'}), isFalse);
    expect(policy.acceptsNonce('two', {'one'}), isTrue);
    expect(
      policy.allowsActuation(
        capabilityValidated: true,
        actuationEnabled: false,
      ),
      isFalse,
    );
  });
  testWidgets('dashboard makes its synthetic, disconnected state explicit', (
    tester,
  ) async {
    final semantics = tester.ensureSemantics();
    await tester.pumpWidget(const OpenCarBridgeApp());

    expect(
      find.text('Synthetic demo · display only · no controls'),
      findsOneWidget,
    );
    expect(find.text('Local transport: disconnected'), findsOneWidget);
    expect(
      find.bySemanticsLabel('Fuel level: Unavailable. Unavailable.'),
      findsOneWidget,
    );
    expect(
      find.bySemanticsLabel(
        'Tire pressure: Last update: 2 hours ago. Stale; not current.',
      ),
      findsOneWidget,
    );
    expect(find.text('OEM warnings'), findsOneWidget);
    expect(find.text('User thresholds'), findsOneWidget);
    expect(find.text('Lock'), findsNothing);
    expect(find.text('Start'), findsNothing);
    semantics.dispose();
  });
}
