import 'package:material_ui/material_ui.dart';

void main() {
  runApp(const OpenCarBridgeApp());
}

enum ReadingState { fresh, stale, unavailable }

class DashboardReading {
  const DashboardReading({
    required this.name,
    required this.displayValue,
    required this.state,
  });

  final String name;
  final String displayValue;
  final ReadingState state;
}

class OpenCarBridgeApp extends StatelessWidget {
  const OpenCarBridgeApp({super.key});

  static const readings = <DashboardReading>[
    DashboardReading(
      name: 'Coolant temperature',
      displayValue: '21.5 °C',
      state: ReadingState.fresh,
    ),
    DashboardReading(
      name: 'Fuel level',
      displayValue: 'Unavailable',
      state: ReadingState.unavailable,
    ),
    DashboardReading(
      name: 'Tire pressure',
      displayValue: 'Last update: 2 hours ago',
      state: ReadingState.stale,
    ),
  ];

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'OpenCarBridge',
      theme: ThemeData(colorSchemeSeed: Colors.teal, useMaterial3: true),
      home: const DashboardPage(),
    );
  }
}

class DashboardPage extends StatelessWidget {
  const DashboardPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Vehicle dashboard')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const Card(
            child: ListTile(
              leading: Icon(Icons.bluetooth_disabled),
              title: Text('Local transport: disconnected'),
              subtitle: Text('Synthetic demo · display only · no controls'),
            ),
          ),
          const SizedBox(height: 8),
          for (final reading in OpenCarBridgeApp.readings)
            _ReadingCard(reading: reading),
          const SizedBox(height: 8),
          const _AlertCard(
            title: 'OEM warnings',
            message: 'No synthetic OEM warning reported',
          ),
          const _AlertCard(
            title: 'User thresholds',
            message: 'No synthetic threshold alert active',
          ),
        ],
      ),
    );
  }
}

class _ReadingCard extends StatelessWidget {
  const _ReadingCard({required this.reading});

  final DashboardReading reading;

  @override
  Widget build(BuildContext context) {
    final stateText = switch (reading.state) {
      ReadingState.fresh => 'Fresh synthetic value',
      ReadingState.stale => 'Stale; not current',
      ReadingState.unavailable => 'Unavailable',
    };
    final value = reading.state == ReadingState.unavailable
        ? 'Unavailable'
        : reading.displayValue;
    return Semantics(
      container: true,
      label: '${reading.name}: $value. $stateText.',
      child: Card(
        child: ListTile(
          title: Text(reading.name),
          subtitle: Text(stateText),
          trailing: Text(value),
        ),
      ),
    );
  }
}

class _AlertCard extends StatelessWidget {
  const _AlertCard({required this.title, required this.message});

  final String title;
  final String message;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      container: true,
      label: '$title. $message.',
      child: Card(
        child: ListTile(title: Text(title), subtitle: Text(message)),
      ),
    );
  }
}
