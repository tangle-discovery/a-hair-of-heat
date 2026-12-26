# Second forecast lock

Recorded 2026-12-26T12:13:57Z. Awaiting public posting by the owner. No target report may be opened before the owner supplies the public link.

SHA-256 of second/forecast.json including the final newline

    0f7a2781b4985f5bd3e3bf754bf82ea616a6470dfa5e153a7db372541580aa55

The file fixes all 33 values, bands, units, allowances and stricter goals for the NASA 19740018139 cold-air stage and ETC9 paper 268 seal. Selection used indexed design snippets only. The design calibration is excluded. Earlier results were used for fitting. The first public preregistration requirement fails.

Run `sha256sum -c second/checksums.txt` from the source root. These are the locked inputs and scoring rules.

    0f7a2781b4985f5bd3e3bf754bf82ea616a6470dfa5e153a7db372541580aa55  second/forecast.json
    e461f6db6c94afe57262cd6007ea6a5bfcdffc7cc2517143e2111fea78f25ec2  second/selection.md
    5928f2be7177851122ec245d0174987b1a074410795b7bcf470ab35366fdf960  second/fit.md
    1828a23419e7ae0342229aa3ada34b84bed60190f7c45879d8d44f856fe7f90a  predict2.py
    e060d7df8032c2d5ef40462b20c3696e82419692e8ef85024394b030bcb404ff  refit.py
    a6b094b8a531660d0604e1c95ca0134a0ab7c790407c2e7cbf53669751d4ba60  blind/observed.json
    4291e42f72039e28c07b83782a81550f4ae94b3efbedd50075f13d75841b662a  blind/forecast.json
