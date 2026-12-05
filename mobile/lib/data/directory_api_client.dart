import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/directory_listing.dart';

class DirectoryApiException implements Exception {
  const DirectoryApiException(this.statusCode);
  final int statusCode;
  @override
  String toString() => 'Directory API request failed ($statusCode)';
}

class DirectoryApiClient {
  DirectoryApiClient({required Uri baseUri, required http.Client httpClient})
      : _baseUri = _validateBaseUri(baseUri), _httpClient = httpClient;
  final Uri _baseUri;
  final http.Client _httpClient;

  static Uri _validateBaseUri(Uri uri) {
    if (uri.scheme != 'https' || uri.host.isEmpty || uri.userInfo.isNotEmpty ||
        uri.hasQuery || uri.hasFragment || (uri.path.isNotEmpty && uri.path != '/')) {
      throw ArgumentError.value(uri, 'baseUri', 'Expected an HTTPS origin');
    }
    return uri;
  }

  Future<DirectoryPage> fetchListings({String? query, String? category, String? region,
      String? country, int limit = 20, String? cursor}) async {
    if (limit < 1 || limit > 50) throw ArgumentError.value(limit, 'limit');
    final q = query?.trim();
    if (q != null && q.isNotEmpty && (q.length > 100 ||
        !RegExp(r'^[\p{L}\p{N} -]+$', unicode: true).hasMatch(q))) {
      throw ArgumentError.value(query, 'query');
    }
    if (category != null && !directoryCategories.contains(category)) throw ArgumentError.value(category, 'category');
    if (region != null && !directoryRegions.contains(region)) throw ArgumentError.value(region, 'region');
    if (country != null && !RegExp(r'^[A-Za-z]{2}$').hasMatch(country)) throw ArgumentError.value(country, 'country');
    if (cursor != null && cursor.length > 512) throw ArgumentError.value(cursor, 'cursor');
    final params = <String, String>{
      'limit': '$limit',
      if (q != null && q.isNotEmpty) 'q': q,
      if (category != null) 'category': category,
      if (region != null) 'region': region,
      if (country != null) 'country': country.toUpperCase(),
      if (cursor != null) 'cursor': cursor,
    };
    final uri = _baseUri.replace(path: '/api/v1/listings', queryParameters: params);
    final response = await _httpClient.get(uri, headers: const {'Accept': 'application/json'});
    if (response.statusCode != 200) throw DirectoryApiException(response.statusCode);
    try {
      final decoded = jsonDecode(response.body);
      if (decoded is! Map<String, dynamic>) throw const FormatException();
      return DirectoryPage.fromJson(decoded);
    } on FormatException {
      throw const DirectoryApiException(502);
    }
  }

  Future<DirectoryListing> fetchListing(String slug) async {
    if (slug.length > 120 || !RegExp(r'^[a-z0-9]+(?:-[a-z0-9]+)*$').hasMatch(slug)) {
      throw ArgumentError.value(slug, 'slug');
    }
    final uri = _baseUri.replace(path: '/api/v1/listings/$slug');
    final response = await _httpClient.get(uri, headers: const {'Accept': 'application/json'});
    if (response.statusCode != 200) throw DirectoryApiException(response.statusCode);
    try {
      final decoded = jsonDecode(response.body);
      if (decoded is! Map<String, dynamic> || decoded['data'] is! Map<String, dynamic>) {
        throw const FormatException();
      }
      return DirectoryListing.fromJson(decoded['data'] as Map<String, dynamic>);
    } on FormatException {
      throw const DirectoryApiException(502);
    }
  }

  void close() => _httpClient.close();
}
