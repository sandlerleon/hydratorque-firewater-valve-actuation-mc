# -*- coding: utf-8 -*-
"""References added for the Process Safety Progress manuscript (journal entries checked against Crossref on 5 December 2026; standards and
reports are cited by designation and were not checked against the publishers' catalogs)."""
from hydratorque_references import LIB

PSP_LIB = dict(LIB)
PSP_LIB.update({
    'Holmstrom2010': 'D. Holmstrom, J. Lay, J. Banks, M. Kaszniak, C. MacKenzie, V. Parasram, Valero–McKee refinery propane release and fire, Process Safety Progress 29 (2010) 322–331. https://doi.org/10.1002/prs.10380',
    'Grim2015': 'L. Grim, D. Tillema, S. Cutchen, M. Wingard, A. Johnson, CSB investigation of Chevron Richmond refinery pipe rupture and fire, Process Safety Progress 34 (2015) 355–359. https://doi.org/10.1002/prs.11766',
    'Paschal2022': 'T. Paschal, A. Sharma, Firewater fuel tank integrity under blast loads from vapor cloud explosions, Process Safety Progress 41 (2022) 547–556. https://doi.org/10.1002/prs.12405',
    'Zhou2020': 'N. Zhou, B. Xu, X. Li, R. Cui, X. Liu, X. Yuan, H. Zhao, An assessment model of fire resources demand for storage of hazardous chemicals, Process Safety Progress 39 (2020) e12135. https://doi.org/10.1002/prs.12135',
    'Pitblado2014': 'R. Pitblado, P. Weijand, Barrier diagram (Bow Tie) quality issues for operating managers, Process Safety Progress 33 (2014) 355–361. https://doi.org/10.1002/prs.11666',
    'Brito2026': 'I. Brito, J.S. Dias, G. Santos, L. Marques, C. Gomes, Dynamic process safety barrier management system based on risk hierarchy, Process Safety Progress 45 (2026) 38–44. https://doi.org/10.1002/prs.70040',
    'Olsen2020': 'J.E. Olsen, Crediting check valves as IPLs? Testing protocol to better understand check valve reliability, Process Safety Progress 39 (2020) e12153. https://doi.org/10.1002/prs.12153',
    'Bukowski2009': 'J.V. Bukowski, W.M. Goble, Analysis of pressure relief valve proof test data, Process Safety Progress 28 (2009) 24–29. https://doi.org/10.1002/prs.10296',
    'Idris2020': 'A.M. Idris, R. Rusli, N.A. Burok, N.H. Mohd Nabil, N.S. Ab Hadi, A.H.M. Abdul Karim, A.F. Ramli, I. Mydin, Human factors influencing the reliability of fire and gas detection system, Process Safety Progress 39 (2020) e12116. https://doi.org/10.1002/prs.12116',
    'Sklet2006': 'S. Sklet, Safety barriers: Definition, classification, and performance, Journal of Loss Prevention in the Process Industries 19 (2006) 494–506. https://doi.org/10.1016/j.jlp.2005.12.004',
    'Hollnagel2008': 'E. Hollnagel, Risk + barriers = safety?, Safety Science 46 (2008) 221–229. https://doi.org/10.1016/j.ssci.2007.06.028',
    'Khakzad2013': 'N. Khakzad, F. Khan, P. Amyotte, Dynamic safety analysis of process systems by mapping bow-tie into Bayesian network, Process Safety and Environmental Protection 91 (2013) 46–53. https://doi.org/10.1016/j.psep.2012.01.005',
    'Landucci2015': 'G. Landucci, F. Argenti, A. Tugnoli, V. Cozzani, Quantitative assessment of safety barrier performance in the prevention of domino scenarios triggered by fire, Reliability Engineering & System Safety 143 (2015) 30–43. https://doi.org/10.1016/j.ress.2015.03.023',
    'Dowell1998': 'A.M. Dowell III, Layer of protection analysis for determining safety integrity level, ISA Transactions 37 (1998) 155–165. https://doi.org/10.1016/S0019-0578(98)00018-4',
    'Dunjo2010': 'J. Dunjó, V. Fthenakis, J.A. Vílchez, J. Arnaldos, Hazard and operability (HAZOP) analysis. A literature review, Journal of Hazardous Materials 173 (2010) 19–32. https://doi.org/10.1016/j.jhazmat.2009.08.076',
    'Apostolakis2004': 'G.E. Apostolakis, How useful is quantitative risk assessment?, Risk Analysis 24 (2004) 515–520. https://doi.org/10.1111/j.0272-4332.2004.00455.x',
    'PateCornell1996': 'M.E. Paté-Cornell, Uncertainties in risk analysis: Six levels of treatment, Reliability Engineering & System Safety 54 (1996) 95–111. https://doi.org/10.1016/S0951-8320(96)00067-1',
    'Kiureghian2009': 'A. Der Kiureghian, O. Ditlevsen, Aleatory or epistemic? Does it matter?, Structural Safety 31 (2009) 105–112. https://doi.org/10.1016/j.strusafe.2008.06.020',
    'Aven2016': 'T. Aven, Risk assessment and risk management: Review of recent advances on their foundation, European Journal of Operational Research 253 (2016) 1–13. https://doi.org/10.1016/j.ejor.2015.12.023',
    'Todini2013': 'E. Todini, L.A. Rossman, Unified framework for deriving simultaneous equation algorithms for water distribution networks, Journal of Hydraulic Engineering 139 (2013) 511–526. https://doi.org/10.1061/(ASCE)HY.1943-7900.0000703',
    'CCPS_LOPA': 'Center for Chemical Process Safety, Layer of Protection Analysis: Simplified Process Risk Assessment, American Institute of Chemical Engineers and Wiley, New York, 2001 (online edition 2010). https://doi.org/10.1002/9780470935590',
    'CCPS_RBPS': 'Center for Chemical Process Safety, Guidelines for Risk Based Process Safety, American Institute of Chemical Engineers and Wiley, Hoboken, NJ, 2007. https://doi.org/10.1002/9780470925119',
    'API2001': 'API RP 2001, Fire Protection in Refineries, American Petroleum Institute, Washington, DC (current edition).',
    'NFPA20': 'NFPA 20, Standard for the Installation of Stationary Pumps for Fire Protection, National Fire Protection Association, Quincy, MA (current edition).',
    'NFPA24': 'NFPA 24, Standard for the Installation of Private Fire Service Mains and Their Appurtenances, National Fire Protection Association, Quincy, MA (current edition).',
    'NFPA25': 'NFPA 25, Standard for the Inspection, Testing, and Maintenance of Water-Based Fire Protection Systems, National Fire Protection Association, Quincy, MA (current edition).',
    'IEC61511': 'IEC 61511-1, Functional safety — Safety instrumented systems for the process industry sector — Part 1: Framework, definitions, system, hardware and application programming requirements, International Electrotechnical Commission, Geneva (current edition).',
    'Swain1983': 'A.D. Swain, H.E. Guttmann, Handbook of Human Reliability Analysis with Emphasis on Nuclear Power Plant Applications, NUREG/CR-1278, U.S. Nuclear Regulatory Commission, Washington, DC, 1983.',
    'Rossman2000': 'L.A. Rossman, EPANET 2 Users Manual, EPA/600/R-00/057, U.S. Environmental Protection Agency, Cincinnati, OH, 2000.',
})
