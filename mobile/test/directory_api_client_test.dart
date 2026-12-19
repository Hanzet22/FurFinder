import 'dart:convert';
import 'package:flutter_test/flutter_test.dart';
import 'package:furfinder_mobile/data/directory_api_client.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

Map<String, Object?> listingJson() => {
  'id': '9d9a8e9b-cc9a-4b8b-a6f8-6f20f2d3c8b1',
  'name': 'Example Community', 'slug': 'example-community', 'category': 'community',
  'summary': 'A public community listing.', 'region': 'Asia-Pacific', 'country_code': 'ID',
  'website_url': 'https://example.org', 'source_url': 'https://example.org/about',
  'is_featured': false, 'verified_at': null, 'created_at': '2026-12-01T00:00:00Z',
};

void main() {
  test('uses only the public GET API and normalizes country filters', () async {
    late http.Request captured;
    final client = DirectoryApiClient(
      baseUri: Uri.parse('https://directory.example.org'),
      httpClient: MockClient((request) async {
        captured = request;
        return http.Response(jsonEncode({
          'data': [listingJson()],
          'page': {'next_cursor': 'opaque-cursor', 'has_more': true, 'limit': 10},
        }), 200);
      }),
    );
    final page = await client.fetchListings(query: 'furry art', category: 'community',
      region: 'Asia-Pacific', country: 'id', limit: 10);
    expect(captured.method, 'GET');
    expect(captured.url.path, '/api/v1/listings');
    expect(captured.url.queryParameters['country'], 'ID');
    expect(captured.headers.containsKey('authorization'), isFalse);
    expect(page.data.single.name, 'Example Community');
    expect(page.nextCursor, 'opaque-cursor');
    client.close();
  });

  test('passes the opaque next-page cursor without modifying it', () async {
    late http.Request captured;
    const cursor = 'opaque.cursor_token-42';
    final client = DirectoryApiClient(
      baseUri: Uri.parse('https://directory.example.org'),
      httpClient: MockClient((request) async {
        captured = request;
        return http.Response(jsonEncode({
          'data': [listingJson()],
          'page': {'next_cursor': null, 'has_more': false, 'limit': 20},
        }), 200);
      }),
    );
    final page = await client.fetchListings(cursor: cursor);
    expect(captured.method, 'GET');
    expect(captured.url.queryParameters['cursor'], cursor);
    expect(page.hasMore, isFalse);
    client.close();
  });

  test('rejects overlong cursors before making a request', () {
    final client = DirectoryApiClient(
      baseUri: Uri.parse('https://directory.example.org'),
      httpClient: MockClient((_) async => http.Response('', 200)),
    );
    expect(() => client.fetchListings(cursor: 'x' * 513), throwsArgumentError);
    client.close();
  });

  test('rejects non-HTTPS API origins', () {
    expect(() => DirectoryApiClient(
      baseUri: Uri.parse('http://directory.example.org'),
      httpClient: MockClient((_) async => http.Response('', 200)),
    ), throwsArgumentError);
  });

  test('does not expose upstream error bodies', () async {
    final client = DirectoryApiClient(
      baseUri: Uri.parse('https://directory.example.org'),
      httpClient: MockClient((_) async => http.Response('sensitive internal detail', 503)),
    );
    await expectLater(client.fetchListings(), throwsA(isA<DirectoryApiException>()));
    client.close();
  });

  test('parses the public detail envelope', () async {
    final client = DirectoryApiClient(
      baseUri: Uri.parse('https://directory.example.org'),
      httpClient: MockClient((_) async => http.Response(jsonEncode({'data': listingJson()}), 200)),
    );
    final listing = await client.fetchListing('example-community');
    expect(listing.slug, 'example-community');
    expect(listing.sourceUrl.host, 'example.org');
    client.close();
  });
}
