"""Sealed data for the QA hunt and review labs: only hashes, never the answers.
The planted-bug patches ship as hunt/hunt-final.pack (zlib and base64, a courtesy against casual spoilers, not security);
this file holds only hashes of the bug locations. Each group lists the accepted names for one bug."""

HUNT_GROUPS = (
    ("df0ad4c6342ec13c4613bdb039c7f789fa4938e74ae562b741de1a671a148d6a",),
    (
        "2d280a777a400d23b6959588d7efe643c8e62fae947f02f8e2389a980d955e0a",
        "e22e42898e1c3471aaaebdcaaf4960c238ca2da850eaab7c9dc2370696b1cb5a",
    ),
    ("f1b76a53c10720e94ce0f43d0cefc9cfd81423a29aa118f64ea896012dff654e",),
    ("114d3f2670278f81c78d353026e6bef4252e74c4bea982e27973594ef52582ec",),
    (
        "aa073c977090a0745b52624325a2b6d6b45a46d924327e197be434865a436158",
        "66eb40476b06e6b138c344344f4c947a3a4bcb0a733d536413479fb8bb58f775",
    ),
    (
        "cf58f266e38e560b28bc3797407f3f5e11082bc89cca31c61a8a481ee7f65883",
        "755dd7b45b80be2bfcb4f72ddd2177d991dc1b85262408daf99f77f54217759d",
    ),
)

REVIEW_HASHES = (
    "1e3d2abdf2688103f7245b9c87356dce592b906c3777184838785edd1a861ca1",
    "266dc4562cf90ca86c3f29f4fa411d5620026b358ed4e96f228699030c3b6c60",
    "25c6025c8400edb889b17e11d0ad9ff08b703b15496cfc84c3851fe7c2398ffc",
)
