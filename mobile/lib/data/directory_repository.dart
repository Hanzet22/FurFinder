import '../models/directory_listing.dart';
import 'directory_api_client.dart';

class DirectoryRepository {
  const DirectoryRepository(this._client);
  final DirectoryApiClient _client;

  Future<DirectoryPage> getPublishedListings({String? query, String? category, String? region,
      String? country, int limit = 20, String? cursor}) =>
      _client.fetchListings(query: query, category: category, region: region,
          country: country, limit: limit, cursor: cursor);

  Future<DirectoryListing> getPublishedListing(String slug) => _client.fetchListing(slug);
}
