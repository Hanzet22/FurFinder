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
  final List<DirectoryListing> _listings = [];
  String? _nextCursor;
  bool _hasMore = false;
  bool _initialLoading = true;
  bool _loadingMore = false;
  String? _initialError;
  String? _loadMoreError;

  @override
  void initState() {
    super.initState();
    _client = DirectoryApiClient(baseUri: widget.apiOrigin, httpClient: http.Client());
    _repository = DirectoryRepository(_client);
    _loadFirstPage();
  }

  Future<void> _loadFirstPage() async {
    setState(() {
      _initialLoading = true;
      _initialError = null;
      _loadMoreError = null;
      _listings.clear();
      _nextCursor = null;
      _hasMore = false;
    });
    try {
      final page = await _repository.getPublishedListings();
      if (!mounted) return;
      setState(() {
        _listings.addAll(page.data);
        _nextCursor = page.nextCursor;
        _hasMore = page.hasMore && page.nextCursor != null;
        _initialLoading = false;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _initialLoading = false;
        _initialError = 'The public directory is unavailable right now.';
      });
    }
  }

  Future<void> _loadNextPage() async {
    final cursor = _nextCursor;
    if (_loadingMore || !_hasMore || cursor == null) return;
    setState(() {
      _loadingMore = true;
      _loadMoreError = null;
    });
    try {
      final page = await _repository.getPublishedListings(cursor: cursor);
      if (!mounted) return;
      setState(() {
        // Keep the first occurrence of each public listing if a cursor window overlaps.
        final knownIds = _listings.map((item) => item.id).toSet();
        for (final item in page.data) {
          if (knownIds.add(item.id)) _listings.add(item);
        }
        _nextCursor = page.nextCursor;
        _hasMore = page.hasMore && page.nextCursor != null;
        _loadingMore = false;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _loadingMore = false;
        _loadMoreError = 'Could not load more listings. Try again.';
      });
    }
  }

  @override
  void dispose() {
    _client.close();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: const Text('FurFinder'),
      actions: [IconButton(
        tooltip: 'Refresh directory',
        onPressed: _initialLoading ? null : _loadFirstPage,
        icon: const Icon(Icons.refresh),
      )],
    ),
    body: _initialLoading
      ? const Center(child: CircularProgressIndicator())
      : _initialError != null
        ? Center(child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(_initialError!, textAlign: TextAlign.center),
              const SizedBox(height: 12),
              FilledButton(onPressed: _loadFirstPage, child: const Text('Try again')),
            ],
          ))
        : _listings.isEmpty
          ? const Center(child: Text('No published listings yet.'))
          : RefreshIndicator(
              onRefresh: _loadFirstPage,
              child: ListView(
                children: [
                  Padding(
                    padding: const EdgeInsets.fromLTRB(16, 18, 16, 10),
                    child: Text('PUBLIC COMMUNITIES · CONVENTIONS · CREATORS',
                      style: Theme.of(context).textTheme.labelMedium),
                  ),
                  for (final item in _listings)
                    ListTile(
                      title: Text(item.name),
                      subtitle: Text('${item.category} · ${item.region}'),
                      trailing: const Icon(Icons.chevron_right),
                      onTap: () => Navigator.of(context).push(MaterialPageRoute<void>(
                        builder: (_) => _ListingDetailScreen(listing: item),
                      )),
                    ),
                  if (_loadMoreError != null)
                    Padding(
                      padding: const EdgeInsets.all(16),
                      child: Text(_loadMoreError!, textAlign: TextAlign.center),
                    ),
                  if (_hasMore)
                    Padding(
                      padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
                      child: Center(child: FilledButton(
                        onPressed: _loadingMore ? null : _loadNextPage,
                        child: _loadingMore
                          ? const SizedBox(width: 18, height: 18,
                              child: CircularProgressIndicator(strokeWidth: 2))
                          : Text(_loadMoreError == null ? 'Load more' : 'Retry loading more'),
                      )),
                    ),
                  if (!_hasMore)
                    const Padding(
                      padding: EdgeInsets.all(20),
                      child: Text('You are up to date.', textAlign: TextAlign.center),
                    ),
                ],
              ),
            ),
  );
}

class _ListingDetailScreen extends StatelessWidget {
  const _ListingDetailScreen({required this.listing});
  final DirectoryListing listing;

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Listing details')),
    body: ListView(
      padding: const EdgeInsets.all(20),
      children: [
        Text(listing.category.toUpperCase(),
          style: Theme.of(context).textTheme.labelMedium),
        const SizedBox(height: 10),
        Text(listing.name, style: Theme.of(context).textTheme.headlineMedium),
        const SizedBox(height: 12),
        Text(listing.summary),
        const SizedBox(height: 20),
        Text('Region: ${listing.region}'),
        if (listing.countryCode != null) Text('Country code: ${listing.countryCode}'),
        Text('Source: ${listing.sourceUrl.host}'),
        Text('Verified: ${listing.verifiedAt?.toLocal().toString() ?? 'Not provided'}'),
        const SizedBox(height: 16),
        SelectableText(listing.websiteUrl.toString()),
        SelectableText(listing.sourceUrl.toString()),
        const SizedBox(height: 12),
        const Text('Check the source before relying on listing details.'),
      ],
    ),
  );
}
