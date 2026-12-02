**Subject** Pattern-count verification on MSNBC and Kosarak

Hi Professor Hosseininasab,

I hope you’re doing well. I used your definition and counted patterns with at least two events. The three standard effspm models, their three large variants, and standalone C++ HTMiner agree at all six settings. On MSNBC, the counts are 13, 254, and 828 at 5%, 1%, and 0.5% minimum support. On Kosarak, they are 329, 1,462, and 758,141 at 1%, 0.5%, and 0.1%.

Spark PrefixSpan also agrees after excluding singletons in the five completed comparisons. The 0.1% Kosarak Spark run is still processing. I also checked the actual patterns on MSNBC at 5%. After converting LargeHTMiner’s internal event IDs back to the original dataset labels, all 13 patterns matched Spark exactly.

Best,
Sandeep
