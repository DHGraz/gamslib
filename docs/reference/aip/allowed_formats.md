# The aip.allowed_formats module

This module provides data about formats allowed in GAMS.
It provides a list of `AllowedFormat` objects und the variable name
`ALLOWED_FORMATS`.


The most relevant function in the module is `is_allowed_format(puid, mime_type, extension)`.
It expects at least on of the parameters and returns `True` if the format described via
the parameters is an allowed format. The precedence of the parameters is
`puid (pronom id) > mime_type > extension`.


::: gamslib.aip.allowed_formats