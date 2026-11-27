"""RThis module defines all formats that are allowed in the GAMS AIPs."""

from dataclasses import dataclass


@dataclass
class AllowedFormat:
    """Information about a file format."""

    puid: str
    mime_type: str
    extension: str
    description: str

    @staticmethod
    def _normalize_value(value: str | None) -> set[str]:
        """Normalize values such as comma-separated extension lists or leading dots."""
        if value is None:
            return set()
        normalized = value.strip().lower()
        if not normalized:
            return set()
        values = {
            part.strip().lstrip(".").lower()
            for part in normalized.split(",")
            if part.strip()
        }
        return values

    def matches(
        self,
        puid: str | None = None,
        mime_type: str | None = None,
        extension: str | None = None,
    ) -> bool:
        """Return True if the given format information matches this FormatInfo."""
        if puid is None and mime_type is None and extension is None:
            raise ValueError(
                "At least one of puid, mime_type, or extension must be provided."
            )

        provided_puids = self._normalize_value(puid)
        if provided_puids and self.puid.lower() in provided_puids:
            return True

        provided_mime_types = self._normalize_value(mime_type)
        if provided_mime_types and any(
            candidate in provided_mime_types
            for candidate in self._normalize_value(self.mime_type)
        ):
            return True

        provided_extensions = self._normalize_value(extension)
        return bool(
            provided_extensions
            and any(
                candidate in provided_extensions
                for candidate in self._normalize_value(self.extension)
            )
        )


ALLOWED_FORMATS = [
    AllowedFormat("x-fmt/14", "text/plain", "", "Macintosh Text File"),
    AllowedFormat("x-fmt/15", "text/plain", "", "MS-DOS Text File"),
    AllowedFormat("x-fmt/16", "text/plain", "", "Unicode Text File"),
    AllowedFormat("x-fmt/18", "text/csv", "csv", "Comma Separated Values"),
    AllowedFormat("x-fmt/21", "text/plain", "ans", "7-bit ANSI Text"),
    AllowedFormat("x-fmt/22", "text/plain", "asc", "7-bit ASCII Text"),
    AllowedFormat(
        "x-fmt/109", "image/svg+xml", "svgz", "Scalable Vector Graphics Compressed"
    ),
    AllowedFormat("x-fmt/111", "text/plain", "txt", "Plain Text File"),
    AllowedFormat(
        "x-fmt/136",
        "audio/x-aiff",
        "aifc",
        "Audio Interchange File Format (compressed)",
    ),
    AllowedFormat(
        "x-fmt/164", "image/x-portable-bitmap", "pbm", "Portable Bitmap Image - ASCII"
    ),
    AllowedFormat("x-fmt/224", "text/css", "css", "Cascading Style Sheet"),
    AllowedFormat(
        "x-fmt/227", "application/gml+xml", "gml", "Geography Markup Language"
    ),
    AllowedFormat("x-fmt/230", "audio/midi", "mid, midi", "MIDI Audio"),
    AllowedFormat("x-fmt/263", "application/zip", "zip", "ZIP Format"),
    AllowedFormat("x-fmt/264", "application/vnd.rar", "rar", "RAR Archive"),
    AllowedFormat("x-fmt/265", "application/x-tar", "tar", "Tape Archive Format"),
    AllowedFormat("x-fmt/266", "application/gzip", "gz, z", "GZIP Format"),
    AllowedFormat(
        "x-fmt/268", "application/x-bzip2", "bz2", "BZIP2 Compressed Archive"
    ),
    AllowedFormat("x-fmt/280", "application/xml", "xsd", "XML Schema Definition"),
    AllowedFormat(
        "x-fmt/281", "application/xml", "xsl", "Extensible Stylesheet Language"
    ),
    AllowedFormat(
        "x-fmt/315", "application/xml-dtd", "dtd", "Document Type Definition"
    ),
    AllowedFormat("x-fmt/315", "text/x-dtd", "dtd", "Document Type Definition"),
    # FormatInfo("fmt/7", "", "", "Tagged Image File Format"),
    # FormatInfo("fmt/8", "", "", "Tagged Image File Format"),
    # FormatInfo("fmt/9", "", "", "Tagged Image File Format"),
    # FormatInfo("fmt/10", "", "", "Tagged Image File Format"),
    # FormatInfo("fmt/14", "application/pdf", "pdf", "Acrobat PDF 1.0 - Portable Document Format"),
    # FormatInfo("fmt/15", "application/pdf", "pdf", "Acrobat PDF 1.1 - Portable Document Format"),
    # FormatInfo("fmt/16", "application/pdf", "pdf", "Acrobat PDF 1.2 - Portable Document Format"),
    # FormatInfo("fmt/17", "application/pdf", "pdf", "Acrobat PDF 1.3 - Portable Document Format"),
    # FormatInfo("fmt/18", "application/pdf", "pdf", "Acrobat PDF 1.4 - Portable Document Format"),
    # FormatInfo("fmt/19", "application/pdf", "pdf", "Acrobat PDF 1.5 - Portable Document Format"),
    AllowedFormat("fmt/91", "image/svg+xml", "svg", "Scalable Vector Graphics"),
    AllowedFormat("fmt/92", "image/svg+xml", "svg", "Scalable Vector Graphics"),
    AllowedFormat(
        "fmt/101", "application/xml, text/xml", "xml", "Extensible Markup Language"
    ),
    AllowedFormat("fmt/97", "text/html", "htm, html", "Hypertext Markup Language"),
    AllowedFormat("fmt/98", "text/html", "htm, html", "Hypertext Markup Language"),
    AllowedFormat("fmt/99", "text/html", "htm, html", "Hypertext Markup Language"),
    AllowedFormat("fmt/100", "text/html", "htm, html", "Hypertext Markup Language"),
    AllowedFormat(
        "fmt/102",
        "application/xhtml+xml",
        "htm, html, xhtml",
        "Extensible Hypertext Markup Language",
    ),
    AllowedFormat(
        "fmt/103",
        "application/xhtml+xml",
        "htm, html, xhtml",
        "Extensible Hypertext Markup Language",
    ),
    AllowedFormat("fmt/96", "text/html", "htm, html", "Hypertext Markup Language"),
    AllowedFormat("fmt/2", "audio/x-wav", "wav", "Broadcast WAVE"),
    AllowedFormat("x-fmt/384", "video/quicktime", "mov, qtm", "Quicktime"),
    AllowedFormat("fmt/93", "model/vrml", "wrl", "Virtual Reality Modeling Language"),
    AllowedFormat("fmt/94", "model/vrml", "wrl", "Virtual Reality Modeling Language"),
    AllowedFormat("fmt/11", "image/png", "png", "Portable Network Graphics"),
    AllowedFormat("fmt/12", "image/png", "png", "Portable Network Graphics"),
    AllowedFormat("fmt/13", "image/png", "png", "Portable Network Graphics"),
    AllowedFormat(
        "fmt/42",
        "image/jpeg",
        "jfi, jfif, jif, jpe, jpeg, jpg",
        "JPEG File Interchange Format",
    ),
    AllowedFormat(
        "fmt/43",
        "image/jpeg",
        "jfi, jfif, jif, jpe, jpeg, jpg",
        "JPEG File Interchange Format",
    ),
    AllowedFormat(
        "fmt/44",
        "image/jpeg",
        "jfi, jfif, jif, jpe, jpeg, jpg",
        "JPEG File Interchange Format",
    ),
    AllowedFormat(
        "fmt/41", "image/jpeg", "jfi, jfif, jif, jpe, jpeg, jpg", "Raw JPEG Stream"
    ),
    AllowedFormat(
        "fmt/112", "image/jpeg", "jpg, spf", "Still Picture Interchange File Format"
    ),
    AllowedFormat(
        "x-fmt/387",
        "image/tiff",
        "tif, tiff",
        "Exchangeable Image File Format (Uncompressed)",
    ),
    AllowedFormat(
        "x-fmt/388",
        "image/tiff",
        "tif, tiff",
        "Exchangeable Image File Format (Uncompressed)",
    ),
    AllowedFormat(
        "x-fmt/389", "audio/x-wav", "wav", "Exchangeable Image File Format (Audio)"
    ),
    AllowedFormat(
        "x-fmt/390",
        "image/jpeg",
        "jpeg, jpg",
        "Exchangeable Image File Format (Compressed)",
    ),
    AllowedFormat(
        "x-fmt/391",
        "image/jpeg",
        "jpeg, jpg",
        "Exchangeable Image File Format (Compressed)",
    ),
    AllowedFormat("fmt/113", "image/jpeg", "", "Still Picture Interchange File Format"),
    AllowedFormat("x-fmt/392", "image/jp2", "jp2", "JP2 (JPEG 2000 part 1)"),
    AllowedFormat("fmt/134", "audio/mpeg", "mp3", "MPEG 1/2 Audio Layer 3"),
    AllowedFormat("fmt/1", "audio/x-wav", "wav", "Broadcast WAVE"),
    AllowedFormat(
        "x-fmt/398",
        "image/jpeg",
        "jpeg, jpg",
        "Exchangeable Image File Format (Compressed)",
    ),
    AllowedFormat(
        "x-fmt/399",
        "image/tiff",
        "tif, tiff",
        "Exchangeable Image File Format (Uncompressed)",
    ),
    AllowedFormat(
        "fmt/95", "application/pdf", "pdf", "Acrobat PDF/A - Portable Document Format"
    ),
    AllowedFormat("fmt/151", "image/jpx", "jpf, jpx", "JPX (JPEG 2000 part 2)"),
    AllowedFormat(
        "fmt/155",
        "image/tiff",
        "cog, tif, tiff",
        "Geographic Tagged Image File Format (GeoTIFF)",
    ),
    AllowedFormat("x-fmt/453", "font/ttf", "ttf", "TrueType Font"),
    AllowedFormat(
        "fmt/199",
        "application/mp4, video/mp4",
        "f4a, f4v, m4a, m4b, m4v, mp4",
        "MPEG-4 Media File",
    ),
    AllowedFormat(
        "fmt/203", "audio/ogg", "ogg", "Ogg Vorbis Codec Compressed Multimedia File"
    ),
    AllowedFormat(
        "fmt/205",
        "",
        "smi, smil",
        "Synchronized Multimedia Integration Language (Generic)",
    ),
    AllowedFormat("fmt/206", "", "sql", "Structured Query Language Data"),
    AllowedFormat(
        "fmt/244",
        "application/vnd.google-earth.kml+xml",
        "kml",
        "Keyhole Markup Language (XML)",
    ),
    AllowedFormat("fmt/280", "", "tex", "LaTeX (Master document)"),
    AllowedFormat("fmt/281", "", "tex", "LaTeX (Subdocument)"),
    AllowedFormat(
        "fmt/282",
        "application/netcdf, application/x-netcdf",
        "cdf, nc",
        "netCDF-3 Classic",
    ),
    AllowedFormat("fmt/353", "image/tiff", "tif, tiff", "Tagged Image File Format"),
    AllowedFormat(
        "fmt/354", "application/pdf", "pdf", "Acrobat PDF/A - Portable Document Format"
    ),
    AllowedFormat("fmt/414", "", "aif, aiff", "Audio Interchange File Format"),
    AllowedFormat("fmt/471", "text/html", "htm, html", "Hypertext Markup Language"),
    AllowedFormat(
        "fmt/476", "application/pdf", "pdf", "Acrobat PDF/A - Portable Document Format"
    ),
    AllowedFormat(
        "fmt/477", "application/pdf", "pdf", "Acrobat PDF/A - Portable Document Format"
    ),
    AllowedFormat(
        "fmt/478", "application/pdf", "pdf", "Acrobat PDF/A - Portable Document Format"
    ),
    AllowedFormat(
        "fmt/479", "application/pdf", "pdf", "Acrobat PDF/A - Portable Document Format"
    ),
    AllowedFormat(
        "fmt/480", "application/pdf", "pdf", "Acrobat PDF/A - Portable Document Format"
    ),
    AllowedFormat(
        "fmt/481", "application/pdf", "pdf", "Acrobat PDF/A - Portable Document Format"
    ),
    # FormatInfo("fmt/566", "image/webp", "webp", "WebP"),
    # FormatInfo("fmt/567", "image/webp", "webp", "WebP"),
    # FormatInfo("fmt/568", "image/webp", "webp", "WebP"),
    AllowedFormat("fmt/569", "", "mk3d, mka, mks, mkv", "Matroska"),
    AllowedFormat("fmt/596", "", "m4a, mp4", "Apple Lossless Audio Codec"),
    # FormatInfo("fmt/616", "font/woff", "woff", "Web Open Font Format"),
    AllowedFormat("fmt/800", "text/csv-schema", "csvs", "CSV Schema"),
    AllowedFormat(
        "fmt/817", "application/json", "json", "JSON Data Interchange Format"
    ),
    AllowedFormat("fmt/818", "", "yaml, yml", "YAML"),
    AllowedFormat("fmt/873", "text/n3", "n3", "Notation3"),
    AllowedFormat("fmt/874", "text/turtle", "ttl", "Turtle"),
    AllowedFormat("fmt/875", "application/rdf+xml", "rdf", "RDF/XML"),
    AllowedFormat("fmt/880", "", "jsonld", "JSON-LD"),
    AllowedFormat(
        "fmt/944", "application/ogg", "ogg, ogv, opus, spx", "Ogg Multimedia Container"
    ),
    AllowedFormat("fmt/945", "video/ogg", "ogg, ogv", "Ogg Theora Video"),
    AllowedFormat(
        "fmt/946",
        "audio/ogg, audio/opus",
        "ogg, opus",
        "Ogg Opus Codec Compressed Multimedia File",
    ),
    AllowedFormat("fmt/947", "audio/ogg", "ogg", "Ogg FLAC Compressed Multimedia File"),
    AllowedFormat(
        "fmt/948",
        "audio/ogg, audio/speex",
        "ogg, spx",
        "Ogg Speex Codec Multimedia File",
    ),
    AllowedFormat("fmt/949", "application/vnd.wordperfect", "wp4, wpd", "WordPerfect"),
    AllowedFormat("fmt/965", "", "mei", "Music Encoding Initiative"),
    AllowedFormat(
        "fmt/1047", "application/gml+xml", "gml", "Geography Markup Language"
    ),
    AllowedFormat("fmt/1098", "", "xz", "XZ File Format"),
    # FormatInfo("fmt/1119", "", "ipynb", "Jupyter Python Notebook"),
    AllowedFormat(
        "fmt/1196",
        "",
        "siard",
        "SIARD (Software-Independent Archiving of Relational Databases)",
    ),
    # FormatInfo("fmt/1281", "application/warc", "warc", "WARC"),
    # FormatInfo("fmt/1355", "application/warc", "warc", "WARC"),
    AllowedFormat("fmt/1367", "application/geo+json", "geojson", "GeoJSON"),
    AllowedFormat(
        "fmt/1474",
        "application/tei+xml",
        "odd, tei, xml",
        "TEI P4 XML - Single Text File",
    ),
    AllowedFormat(
        "fmt/1475", "application/tei+xml", "odd, tei, xml", "TEI P4 XML - Corpus File"
    ),
    AllowedFormat(
        "fmt/1476", "application/tei+xml", "odd, tei, xml", "TEI P5 - Single Text File"
    ),
    AllowedFormat(
        "fmt/1477", "application/tei+xml", "odd, tei, xml", "TEI P5 XML - Corpus File"
    ),
    AllowedFormat(
        "fmt/1507",
        "image/jpeg",
        "jpeg, jpg",
        "Exchangeable Image File Format (Compressed)",
    ),
    # FormatInfo("fmt/1565", "", "rst", "reStructuredText"),
    # FormatInfo("fmt/1671", "", "z", "Z Compressed Data"),
    AllowedFormat("fmt/1794", "image/jp2", "j2c, j2k, jpc", "JPEG 2000 Codestream"),
    AllowedFormat(
        "fmt/1910", "application/pdf", "pdf", "Acrobat PDF/A - Portable Document Format"
    ),
    AllowedFormat(
        "fmt/1911", "application/pdf", "pdf", "Acrobat PDF/A - Portable Document Format"
    ),
    AllowedFormat(
        "fmt/1912", "application/pdf", "pdf", "Acrobat PDF/A - Portable Document Format"
    ),
    AllowedFormat("fmt/2054", "", "jsonl", "JSON Lines Text Format"),
    AllowedFormat("fmt/2065", "application/toml", "toml", "TOML"),
]


def is_allowed_format(puid: str | None, mime_type: str | None, extension: str) -> bool:
    """Check if the content file format is allowed."""

    for formatinfo in ALLOWED_FORMATS:
        if formatinfo.matches(puid=puid, mime_type=mime_type, extension=extension):
            return True
    return False
