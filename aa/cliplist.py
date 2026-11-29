"""YouTube clip candidates per scene, numbered by the v1 VO files (from the v1 prompt's YOUTUBE CLIPS section).
Banned (never fetched): x5iPdOY9dEY eWo6g-N5fRQ LWMiio0Fwm8 (children), TjvDuO4Br4Y lOuN9XQ7qjA (Piranha film scenes), BBC Hindi, every bio video (UkeMp1ov-co)."""
C = {
 2: ["VX-KarBaQ3Y", "cly51CqaKS0"], 3: ["5ma1tPgNxMw", "Gy4iLsCBigo"], 4: ["gLWjedddfDs", "LugSeIWfRuc"], 5: ["QLVWWAyhEJg"],
 6: ["i56AcS28Vi4", "gq0BN-I-odI"], 7: ["Utk0HURml4U", "GIZBIBdu2SU"], 8: ["Nu-6dyjvNiY", "mavaApvMtCo"], 9: ["hucLM3CG6bE", "NMxM1TTaU-A"],
 10: ["QTOfHlVLkE0", "lvAbIKP9gcM"], 11: ["9YfubdHYYkE", "Te-laWP_bGY", "-FQckf1Tl_E"], 12: ["IWo9CXbPDZ4", "LzPIw-w1f-o"],
 13: ["h9euqA24z5E", "dRSAJhKN3jU"], 14: ["chfaYFx1amA", "-I_IEFS83qQ"], 16: ["j8k3sScz1-0", "LXsOGO8JkCE"], 17: ["jRkYv_8dZHs", "tqUQdbQ8vwY"],
 19: ["6PylP3k0zeA", "IeHmyLjwZEY"], 20: ["l2A3OEMqya4", "YHpb1B0VosY"], 21: ["Ja1uXmx2Zxw", "3Ts5QsT4Nfw"], 22: ["oJ30jlh9MoE", "oiErJ0UyWA8"],
 23: ["S4CnngSHEzc", "F98PrfeNPjA"], 24: ["S-WbDBQFo9I", "6NkX_6Fo0s4"], 25: ["b1pjA7lW7Hk", "gzCXdkFN3mQ"], 26: ["86MjLYwLsJg", "9j7jaGjdrbE", "UMKipDE7t1g"],
 27: ["nzAOmGe1S00", "r9nCcxr68Xs"], 28: ["y1T7LP8gpFA", "cU08bnCNAEA"], 29: ["wZfs22E7JmI"], 30: ["AF53vF-BvmI", "EOt8FKS84Yw"], 31: ["YNMyko6jK4g"],
 32: ["mJ4_mNdbfIs", "gpFIOVHLEW8"], 33: ["HaR-T5-9WlY"], 34: ["TOawjiVKaOU", "q6t1J7Bv834"], 35: ["J1CNfveB9bc"], 36: ["CxAedq5ev0g"],
 37: ["vyNxo6mdEXQ", "5eKUhl5M1AM"], 38: ["B9l96IvaQ8U", "E-TF8CmJMy8"], 39: ["ckjsu_vc6V4", "YU8HEteEp1k"], 40: ["egwgSy2C9s8", "PlvJd6s4ZJM"],
 41: ["ReUGoaV3bOM", "HKZy_xqd6Lc"], 42: ["bruDG_bRW1w", "ycK6HSMBGDc", "8g7TQd-IHlk"], 43: ["JM5LXyRdtvk"], 44: ["nMuXdTrays4", "Rox87lX_CYU"],
 46: ["oiqfFh9VYs4", "KaIDt9bcpvk"], 47: ["a1nlCAE62ng", "FOGu8gwXlic"], 48: ["0DVXWe0SJ0E", "hCUDujyVrBo"],
 49: ["NS2pJcfPLco", "gKaS40BrXeI"], 50: ["NAzi089H9gg", "CctuWR6ufVw"], 51: ["HlSSzzaaRVs", "Bnd3sxR8Jnw"],
}
BANNED = {"x5iPdOY9dEY", "eWo6g-N5fRQ", "LWMiio0Fwm8", "TjvDuO4Br4Y", "lOuN9XQ7qjA", "UkeMp1ov-co"}
assert not BANNED & {v for l in C.values() for v in l}
