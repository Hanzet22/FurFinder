import 'package:material_ui/material_ui.dart';
import 'package:http/http.dart' as http;
import 'data/directory_api_client.dart';
import 'data/directory_repository.dart';
import 'models/directory_listing.dart';

void main() {
  const value = String.fromEnvironment('FURFINDER_API_BASE_URL');
  runApp(FurFinderApp(apiOrigin: Uri.tryParse(value)));
}

bool _isHttpsOrigin(Uri? uri) => uri != null &&
    uri.scheme == 'https' &&
    uri.host.isNotEmpty &&
    uri.userInfo.isEmpty &&
    !uri.hasQuery &&
    !uri.hasFragment &&
    (uri.path.isEmpty || uri.path == '/');

class FurFinderApp extends StatelessWidget {
  const FurFinderApp({super.key, required this.apiOrigin});
  final Uri? apiOrigin;

  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'FurFinder',
    theme: ThemeData(
      colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF477C88)),
      useMaterial3: true,
    ),
    home: !_isHttpsOrigin(apiOrigin)
        ? const _ConfigurationScreen()
        : _ExploreScreen(apiOrigin: apiOrigin!),
  );
}

class _ConfigurationScreen extends StatelessWidget {
  const _ConfigurationScreen();
  @override
  Widget build(BuildContext context) => const Scaffold(
    body: Center(child: Padding(
      padding: EdgeInsets.all(24),
      child: Text(
        'FurFinder API is not configured. Set the HTTPS FURFINDER_API_BASE_URL build value to enable public discovery.',
        textAlign: TextAlign.center,
      ),
    )),
  );
}

class _ExploreScreen extends StatefulWidget {
  const _ExploreScreen({required this.apiOrigin});
  final Uri apiOrigin;
  @override
  State<_ExploreScreen> createState() => _ExploreScreenState();
}

class _ExploreScreenState extends State<_ExploreScreen> {
  late final DirectoryApiClient _client;
  late final DirectoryRepository _repository;
  late Future<DirectoryPage> _page;

  @override
  void initState() {
    super.initState();
    _client = DirectoryApiClient(baseUri: widget.apiOrigin, httpClient: http.Client());
    _repository = DirectoryRepository(_client);
    _page = _repository.getPublishedListings();
  }

  void _retry() => setState(() => _page = _repository.getPublishedListings());

  @override
  void dispose() {
    _client.close();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('FurFinder')),
    body: FutureBuilder<DirectoryPage>(
      future: _page,
      builder: (context, snapshot) {
        if (snapshot.connectionState == ConnectionState.waiting) {
          return const Center(child: CircularProgressIndicator());
        }
        if (snapshot.hasError) {
          return Center(child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Text('The public directory is unavailable right now.'),
              const SizedBox(height: 12),
              FilledButton(onPressed: _retry, child: const Text('Try again')),
            ],
          ));
        }
        final listings = snapshot.data?.data ?? const <DirectoryListing>[];
        if (listings.isEmpty) return const Center(child: Text('No published listings yet.'));
        return ListView.separated(
          itemCount: listings.length,
          separatorBuilder: (_, __) => const Divider(height: 1),
          itemBuilder: (context, index) {
            final item = listings[index];
            return ListTile(
              title: Text(item.name),
              subtitle: Text('${item.category} · ${item.region}'),
            );
          },
        );
      },
    ),
  );
}
