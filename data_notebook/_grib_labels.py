"""Display labels for the GRIB2 inventories.

From reki 5023d7e15f231ade263e34ca98728be1b8b9840a, src/reki/readers/grib/config/param_registry.yaml.
Source SHA-256 is 795f046b87d439dcf0e26d94587c20d3a0276bebda277df1db1fd251d5bfaabf.
Variants are ordered by decreasing specificity and then by reverse source order.
"""

# Each triple provides the default CEMC label, WGRIB2 label, and conditional CEMC labels.
GRIB_LABELS = {
    (0, 0, 0): ('t', 'TMP', (
        ({'first_level_type': 106, 'first_level': 1, 'second_level_type': 106, 'second_level': 2}, 'st(100-200)'),
        ({'first_level_type': 106, 'first_level': 0.4, 'second_level_type': 106, 'second_level': 1}, 'st(40-100)'),
        ({'first_level_type': 106, 'first_level': 0.1, 'second_level_type': 106, 'second_level': 0.4}, 'st(10-40)'),
        ({'first_level_type': 106, 'first_level': 0, 'second_level_type': 106, 'second_level': 0.1}, 'st(0-10)'),
        ({'first_level_type': 103, 'first_level': 2}, 't2m'),
        ({'first_level_type': 106}, 'st'),
        ({'first_level_type': 1}, 'ts'),
    )),
    (0, 0, 3): ('thetaSe', 'EPOT', ()),
    (0, 0, 4): ('mx2t', 'TMAX', (
        ({'first_level_type': 103, 'first_level': 2, 'stepType': 'max'}, 'mx2t'),
    )),
    (0, 0, 5): ('mn2t', 'TMIN', (
        ({'first_level_type': 103, 'first_level': 2, 'stepType': 'min'}, 'mn2t'),
    )),
    (0, 0, 6): ('td', 'DPT', (
        ({'first_level_type': 103, 'first_level': 2}, 'td2m'),
    )),
    (0, 0, 7): ('ttd', 'DEPR', ()),
    (0, 0, 10): ('slhf', 'LHTFL', ()),
    (0, 0, 17): ('SKINT', 'SKINT', ()),
    (0, 0, 24): ('hfx', None, (
        ({'first_level_type': 1, 'stepType': 'accum'}, 'hfx'),
    )),
    (0, 0, 224): ('tadv', None, ()),
    (0, 0, 225): ('saunaidx', None, ()),
    (0, 0, 226): ('htdn', None, ()),
    (0, 0, 227): ('ata', None, ()),
    (0, 0, 228): ('tn', None, ()),
    (0, 0, 229): ('thp', None, ()),
    (0, 1, 0): ('q', 'SPFH', (
        ({'first_level_type': 106, 'first_level': 1, 'second_level_type': 106, 'second_level': 2}, 'sw(100-200)'),
        ({'first_level_type': 106, 'first_level': 0.4, 'second_level_type': 106, 'second_level': 1}, 'sw(40-100)'),
        ({'first_level_type': 106, 'first_level': 0.1, 'second_level_type': 106, 'second_level': 0.4}, 'sw(10-40)'),
        ({'first_level_type': 106, 'first_level': 0, 'second_level_type': 106, 'second_level': 0.1}, 'sw(0-10)'),
        ({'first_level_type': 103, 'first_level': 2}, 'q2m'),
        ({'first_level_type': 106}, 'sw'),
    )),
    (0, 1, 1): ('rh', 'RH', (
        ({'first_level_type': 103, 'first_level': 2}, 'rh2m'),
    )),
    (0, 1, 3): ('pwat', 'PWAT', (
        ({'first_level_type': 10}, 'pwat'),
    )),
    (0, 1, 8): ('rain', 'APCP', (
        ({'first_level_type': 1, 'stepType': 'accum'}, 'rain'),
    )),
    (0, 1, 9): ('rainnc', 'NCPCP', (
        ({'first_level_type': 1, 'stepType': 'accum'}, 'rainnc'),
    )),
    (0, 1, 10): ('rainc', 'ACPCP', (
        ({'first_level_type': 1, 'stepType': 'accum'}, 'rainc'),
    )),
    (0, 1, 11): ('sd', 'SNOD', (
        ({'first_level_type': 1}, 'sd'),
    )),
    (0, 1, 19): ('precitype', 'PTYPE', ()),
    (0, 1, 22): ('qc', 'CLMR', ()),
    (0, 1, 23): ('qi', 'ICMR', ()),
    (0, 1, 24): ('qr', 'RWMR', ()),
    (0, 1, 25): ('qs', 'SNMR', ()),
    (0, 1, 29): ('sf', 'ASNOW', (
        ({'first_level_type': 1, 'stepType': 'accum'}, 'sf'),
    )),
    (0, 1, 32): ('graupel', 'GRLE', ()),
    (0, 1, 53): ('TSRWE', 'TSRWE', ()),
    (0, 1, 64): ('tvw', 'TCIWV', (
        ({'first_level_type': 10}, 'tvw'),
    )),
    (0, 1, 69): ('tcw', 'TCOLW', (
        ({'first_level_type': 10}, 'tcw'),
    )),
    (0, 1, 70): ('tiw', 'TCOLI', (
        ({'first_level_type': 10}, 'tiw'),
    )),
    (0, 1, 224): ('qflx', None, ()),
    (0, 1, 225): ('qdiv', 'FRZR', ()),
    (0, 1, 226): ('src', None, ()),
    (0, 1, 227): ('ro', None, ()),
    (0, 1, 228): ('pc', None, (
        ({'first_level_type': 1}, 'pc'),
    )),
    (0, 1, 229): ('qfxsfc', None, (
        ({'first_level_type': 1}, 'qfxsfc'),
    )),
    (0, 1, 230): ('qpe', None, ()),
    (0, 1, 231): ('rhmax', None, (
        ({'first_level_type': 103, 'first_level': 2}, 'rhmax2m'),
    )),
    (0, 1, 232): ('rhmin', None, (
        ({'first_level_type': 103, 'first_level': 2}, 'rhmin2m'),
    )),
    (0, 1, 233): ('rainp', None, ()),
    (0, 1, 234): ('rainpr', None, ()),
    (0, 1, 235): ('rainh', None, ()),
    (0, 1, 236): ('hail', None, ()),
    (0, 1, 237): ('raint', None, ()),
    (0, 1, 238): ('light', None, ()),
    (0, 1, 239): ('hi', 'HI', (
        ({'first_level_type': 1}, 'hi'),
    )),
    (0, 1, 240): ('II', None, ()),
    (0, 1, 241): ('rain5max', None, (
        ({'first_level_type': 1, 'stepType': 'max'}, 'rain5max'),
    )),
    (0, 2, 2): ('u', 'UGRD', (
        ({'first_level_type': 103, 'first_level': 10, 'stepType': 'max', 'time_range_hours': 3}, 'u10mmax#3'),
        ({'first_level_type': 103, 'first_level': 10, 'stepType': 'max', 'time_range_hours': 1}, 'u10mmax#1'),
        ({'first_level_type': 103, 'first_level': 10, 'stepType': 'max'}, 'u10mmax'),
        ({'first_level_type': 103, 'first_level': 10, 'stepType': 'instant'}, 'u10m'),
    )),
    (0, 2, 3): ('v', 'VGRD', (
        ({'first_level_type': 103, 'first_level': 10, 'stepType': 'max', 'time_range_hours': 3}, 'v10mmax#3'),
        ({'first_level_type': 103, 'first_level': 10, 'stepType': 'max', 'time_range_hours': 1}, 'v10mmax#1'),
        ({'first_level_type': 103, 'first_level': 10, 'stepType': 'max'}, 'v10mmax'),
        ({'first_level_type': 103, 'first_level': 10, 'stepType': 'instant'}, 'v10m'),
    )),
    (0, 2, 9): ('w', 'DZDT', (
        ({'first_level_type': 100, 'stepType': 'max', 'time_range_hours': 3}, 'wmax#3'),
        ({'first_level_type': 100, 'stepType': 'max', 'time_range_hours': 1}, 'wmax#1'),
        ({'first_level_type': 100, 'stepType': 'max'}, 'wmax'),
        ({'first_level_type': 100}, 'w'),
    )),
    (0, 2, 12): ('vor', 'RELV', ()),
    (0, 2, 13): ('div', 'RELD', ()),
    (0, 2, 22): ('gust', 'GUST', ()),
    (0, 2, 25): ('shr', 'VWSH', (
        ({'first_level_type': 103, 'first_level': 6000, 'second_level_type': 103, 'second_level': 0}, 'shr(0-6000)'),
        ({'first_level_type': 103, 'first_level': 3000, 'second_level_type': 103, 'second_level': 0}, 'shr(0-3000)'),
        ({'first_level_type': 103, 'first_level': 1000, 'second_level_type': 103, 'second_level': 0}, 'shr(0-1000)'),
    )),
    (0, 2, 224): ('voradv', None, ()),
    (0, 2, 225): ('mpv1', None, ()),
    (0, 2, 226): ('mpv2', None, ()),
    (0, 2, 227): ('wess', None, (
        ({'first_level_type': 1}, 'wess'),
    )),
    (0, 2, 228): ('nsss', None, (
        ({'first_level_type': 1}, 'nsss'),
    )),
    (0, 2, 229): ('thunwind', None, ()),
    (0, 2, 230): ('seawave', None, ()),
    (0, 2, 231): ('weph', None, ()),
    (0, 2, 232): ('haze', None, ()),
    (0, 2, 233): ('apd', None, ()),
    (0, 2, 234): ('fog', None, ()),
    (0, 2, 235): ('vi', None, ()),
    (0, 2, 236): ('wi', None, (
        ({'first_level_type': 1}, 'wi'),
    )),
    (0, 2, 237): ('shrmax', None, (
        ({'first_level_type': 103, 'first_level': 600, 'second_level_type': 103, 'second_level': 0}, 'shrmax(0-600)'),
    )),
    (0, 2, 238): ('shrmaxdir', None, (
        ({'first_level_type': 103, 'first_level': 600, 'second_level_type': 103, 'second_level': 0}, 'shrmaxdir(0-600)'),
    )),
    (0, 3, 0): ('ps', 'PRES', (
        ({'first_level_type': 1}, 'ps'),
    )),
    (0, 3, 1): ('psl', 'PRMSL', (
        ({'first_level_type': 101}, 'psl'),
    )),
    (0, 3, 5): ('h', 'HGT', (
        ({'first_level_type': 1}, 'zs'),
        ({'first_level_type': 100}, 'h'),
    )),
    (0, 3, 18): ('pblh', 'HPBL', (
        ({'first_level_type': 1}, 'pblh'),
    )),
    (0, 3, 26): ('pi', None, ()),
    (0, 3, 224): ('pip', None, ()),
    (0, 3, 225): ('ht0', None, (
        ({'first_level_type': 1}, 'ht0'),
    )),
    (0, 3, 226): ('ht2', None, (
        ({'first_level_type': 1}, 'ht2'),
    )),
    (0, 3, 227): ('hib', None, ()),
    (0, 3, 228): ('znt', None, (
        ({'first_level_type': 1}, 'znt'),
    )),
    (0, 4, 8): ('gusw', 'USWRF', (
        ({'first_level_type': 8}, 'tusw'),
        ({'first_level_type': 1}, 'gusw'),
    )),
    (0, 4, 9): ('gsw', 'NSWRF', (
        ({'first_level_type': 8, 'stepType': 'accum'}, 'tsw'),
    )),
    (0, 4, 11): ('gswc', 'NSWRFCS', (
        ({'first_level_type': 8}, 'tswc'),
        ({'first_level_type': 1}, 'gswc'),
    )),
    (0, 4, 53): ('guswc', 'USWRFCS', (
        ({'first_level_type': 8}, 'tuswc'),
        ({'first_level_type': 1}, 'guswc'),
    )),
    (0, 4, 227): ('btv', None, ()),
    (0, 4, 228): ('bti', None, ()),
    (0, 5, 4): ('gulw', 'ULWRF', (
        ({'first_level_type': 8}, 'tulw'),
        ({'first_level_type': 1}, 'gulw'),
    )),
    (0, 5, 5): ('glw', 'NLWRF', ()),
    (0, 5, 8): ('gdlwc', 'DLWRFCS', (
        ({'first_level_type': 1}, 'gdlwc'),
    )),
    (0, 5, 224): ('gulwc', None, (
        ({'first_level_type': 8}, 'tulwc'),
        ({'first_level_type': 1}, 'gulwc'),
    )),
    (0, 6, 1): ('tcc', 'TCDC', ()),
    (0, 6, 3): ('lcc', 'LCDC', ()),
    (0, 6, 4): ('mcc', 'MCDC', ()),
    (0, 6, 5): ('hcc', 'HCDC', ()),
    (0, 6, 11): ('cldb', 'CDCB', ()),
    (0, 6, 12): ('cldt', 'CDCTOP', ()),
    (0, 6, 13): ('ceiling', 'CEIL', ()),
    (0, 6, 22): ('cc', 'CDCC', ()),
    (0, 7, 0): ('pli', 'PLI', (
        ({'first_level_type': 1}, 'pli'),
    )),
    (0, 7, 1): ('bli', 'BLI', ()),
    (0, 7, 2): ('kidx', 'KX', (
        ({'first_level_type': 101}, 'kidx'),
    )),
    (0, 7, 4): ('tti', 'TOTALX', (
        ({'first_level_type': 1}, 'tti'),
    )),
    (0, 7, 5): ('sweatidx', 'SX', (
        ({'first_level_type': 1}, 'sweatidx'),
    )),
    (0, 7, 6): ('cape', 'CAPE', (
        ({'first_level_type': 1}, 'cape'),
    )),
    (0, 7, 7): ('cin', 'CIN', (
        ({'first_level_type': 1}, 'cin'),
    )),
    (0, 7, 8): ('srh', 'HLCY', (
        ({'first_level_type': 103, 'first_level': 3000, 'second_level_type': 103, 'second_level': 0}, 'srh(0-3000)'),
        ({'first_level_type': 103, 'first_level': 1000, 'second_level_type': 103, 'second_level': 0}, 'srh(0-1000)'),
    )),
    (0, 7, 12): ('ri', 'RI', (
        ({'first_level_type': 166}, 'ripbl'),
        ({'first_level_type': 1}, 'risfc'),
    )),
    (0, 7, 13): ('si', 'SHWINX', (
        ({'first_level_type': 1}, 'si'),
    )),
    (0, 7, 15): ('uhmax', 'UPHL', (
        ({'first_level_type': 103, 'first_level': 5000, 'second_level_type': 103, 'second_level': 2000, 'stepType': 'max'}, 'uhmax(2000-5000)'),
        ({'stepType': 'max'}, 'uhmax'),
    )),
    (0, 7, 224): ('dcape', 'DCAPE', ()),
    (0, 7, 225): ('ssi', None, ()),
    (0, 7, 226): ('asi', None, ()),
    (0, 16, 3): ('echotop', 'RETOP', ()),
    (0, 16, 224): ('cdbz', 'CR', (
        ({'stepType': 'max', 'time_range_hours': 3}, 'cdbzmax#3'),
        ({'stepType': 'max', 'time_range_hours': 1}, 'cdbzmax#1'),
        ({'stepType': 'max'}, 'cdbzmax'),
    )),
    (0, 16, 225): ('dbz', None, (
        ({'stepType': 'max', 'time_range_hours': 3}, 'dbzmax#3'),
        ({'stepType': 'max'}, 'dbzmax'),
    )),
    (0, 16, 226): ('dbzmaxh', None, ()),
    (0, 19, 0): ('vis', 'VIS', (
        ({'first_level_type': 1}, 'vis'),
    )),
    (0, 19, 1): ('albedo', 'ALBDO', (
        ({'first_level_type': 1}, 'albedo'),
    )),
    (0, 19, 224): ('fogh', None, (
        ({'first_level_type': 1}, 'fogh'),
    )),
    (0, 19, 225): ('fogod', None, (
        ({'first_level_type': 1}, 'fogod'),
    )),
    (2, 0, 2): ('TSOIL', 'TSOIL', ()),
    (2, 0, 22): ('SOIL_M', 'SOIL_M', ()),
    (2, 0, 24): ('sshf', 'HFLUX', ()),
}
