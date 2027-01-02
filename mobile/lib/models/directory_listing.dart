const directoryCategories = <String>{'community', 'convention', 'artist', 'organization', 'industry', 'resource'};
const directoryRegions = <String>{'North America', 'Europe', 'Asia-Pacific', 'Latin America', 'Middle East & Africa'};

class DirectoryListing {
  const DirectoryListing({required this.id, required this.name, required this.slug, required this.category, required this.summary, required this.region, required this.countryCode, required this.websiteUrl, required this.sourceUrl, required this.isFeatured, required this.verifiedAt, required this.createdAt});
  final String id, name, slug, category, summary, region;
  final String? countryCode;
  final Uri websiteUrl, sourceUrl;
  final bool isFeatured;
  final DateTime? verifiedAt;
  final DateTime createdAt;

  factory DirectoryListing.fromJson(Map<String, dynamic> json) {
    String requiredString(String key) {
      final value = json[key];
      if (value is! String || value.isEmpty) throw FormatException('Invalid public listing field: $key');
      return value;
    }
    Uri httpsUri(String key) {
      final uri = Uri.tryParse(requiredString(key));
      if (uri == null || uri.scheme != 'https' || uri.host.isEmpty || uri.userInfo.isNotEmpty) {
        throw FormatException('Invalid public listing URL: $key');
      }
      return uri;
    }
    final category = requiredString('category');
    final region = requiredString('region');
    final country = json['country_code'];
    final verified = json['verified_at'];
    if (!directoryCategories.contains(category) || !directoryRegions.contains(region)) {
      throw const FormatException('Unknown public listing category or region');
    }
    if (country != null && (country is! String || !RegExp(r'^[A-Z]{2}$').hasMatch(country))) {
      throw const FormatException('Invalid country code');
    }
    if (verified != null && verified is! String) throw const FormatException('Invalid verification timestamp');
    if (json['is_featured'] is! bool) throw const FormatException('Invalid featured flag');
    final createdAt = DateTime.tryParse(requiredString('created_at'));
    final verifiedAt = verified == null ? null : DateTime.tryParse(verified as String);
    if (createdAt == null || (verified != null && verifiedAt == null)) {
      throw const FormatException('Invalid listing timestamp');
    }
    return DirectoryListing(
      id: requiredString('id'), name: requiredString('name'), slug: requiredString('slug'),
      category: category, summary: requiredString('summary'), region: region,
      countryCode: country as String?, websiteUrl: httpsUri('website_url'),
      sourceUrl: httpsUri('source_url'), isFeatured: json['is_featured'] as bool,
      verifiedAt: verifiedAt, createdAt: createdAt,
    );
  }
}

class DirectoryPage {
  const DirectoryPage({required this.data, required this.nextCursor, required this.hasMore, required this.limit});
  final List<DirectoryListing> data;
  final String? nextCursor;
  final bool hasMore;
  final int limit;

  factory DirectoryPage.fromJson(Map<String, dynamic> json) {
    final rows = json['data'];
    final page = json['page'];
    if (rows is! List || page is! Map<String, dynamic>) throw const FormatException('Invalid public directory page');
    final cursor = page['next_cursor'], hasMore = page['has_more'], limit = page['limit'];
    if ((cursor != null && cursor is! String) || hasMore is! bool || limit is! int || limit < 1 || limit > 50) {
      throw const FormatException('Invalid public directory pagination');
    }
    return DirectoryPage(
      data: rows.map((row) {
        if (row is! Map<String, dynamic>) throw const FormatException('Invalid public listing row');
        return DirectoryListing.fromJson(row);
      }).toList(growable: false),
      nextCursor: cursor as String?, hasMore: hasMore, limit: limit,
    );
  }
}
