#!/usr/bin/env python3
"""
Download and consolidate RBI NEFT bank branch data from multiple Excel files.
"""

import requests
import pandas as pd
from pathlib import Path
import time

# List of all Excel file URLs
excel_urls = [
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_02.xlsx", "Abhyudaya Cooperative Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_76.xlsx", "Ahmedabad Mercantile Cooperative Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_240.xlsx", "Ahmednagar Merchants Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_194.xlsx", "Airtel Payments Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_161.xlsx", "Akola Janata Commercial Cooperative Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_105.xlsx", "Almora Urban Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_227.xlsx", "Ambarnath Jaihind Cooperative Bank Limited, Ambarnath"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_106.xlsx", "Apna Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_269.xlsx", "Arvind Sahakari Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_107.xlsx", "Australia and New Zealand Banking Group Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_204.xlsx", "AU Small Finance Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_05.xlsx", "Axis Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_178.xlsx", "Bandhan Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_06.xlsx", "Bank of America"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_07.xlsx", "Bank of Bahrein and Kuwait"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_08.xlsx", "Bank of Baroda"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_09.xlsx", "Bank of Ceylon"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_293.xlsx", "Bank of China Limited India Branch"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_10.xlsx", "Bank of India"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_11.xlsx", "Bank of Maharashtra"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_13.xlsx", "Barclays Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_14.xlsx", "Bassein Catholic Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_228.xlsx", "Bhagini Nivedita Sahakari Bank Limited, Pune"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_77.xlsx", "Bharat Cooperative Bank Mumbai Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_271.xlsx", "Bombay Mercantile Cooperative Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_15.xlsx", "BNP Paribas Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_16.xlsx", "Canara Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_192.xlsx", "Capital Small Finance Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_18.xlsx", "Central Bank of India"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_283.xlsx", "Chhattisgarh Rajya Gramin Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_20.xlsx", "CITI Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_21.xlsx", "Citizen Credit Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_22.xlsx", "City Union Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_266.xlsx", "Coastal Local Area Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_24.xlsx", "Credit Agricole Corporate and Investment Bank Calyon Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_251.xlsx", "CSB Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_253.xlsx", "CTBC Bank Co Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_279.xlsx", "Darussalam Cooperative Urban Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_25.xlsx", "DBS Bank India Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_28.xlsx", "DCB Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_189.xlsx", "Deogiri Nagari Sahakari Bank Limited, Aurangabad"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_172.xlsx", "Deposit Insurance and Credit Guarantee Corporation"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_27.xlsx", "Deustche Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_29.xlsx", "Dhanalakshmi Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_213.xlsx", "DMK Jaoli Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_174.xlsx", "Doha Bank Q.P.S.C"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_31.xlsx", "Dombivli Nagari Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_218.xlsx", "Durgapur Steel Peoples Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_210.xlsx", "Emirates NBD Bank (P.J.S.C)"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_200.xlsx", "Esaf Small Finance Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_193.xlsx", "Equitas Small Finance Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_175.xlsx", "Export Import Bank of India"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_79.xlsx", "Federal Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_207.xlsx", "FINO Payments Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_211.xlsx", "First Abu Dhabi Bank PJSC"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_56.xlsx", "G P Parsik Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_231.xlsx", "GS Mahanagar Cooperative Bank Limited, Mumbai"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_294.xlsx", "Guardian Souharda Sahakari Bank Niyamita"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_33.xlsx", "HDFC Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_237.xlsx", "Haryana State Cooperative Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_188.xlsx", "Himachal Pradesh State Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_34.xlsx", "HSBC Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_280.xlsx", "Hutatma Sahakari Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_35.xlsx", "ICICI Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_36.xlsx", "IDBI Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_180.xlsx", "IDFC First Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_37.xlsx", "Indian Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_224.xlsx", "India Post Payment Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_39.xlsx", "Indusind Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_38.xlsx", "Indian Overseas Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_154.xlsx", "Industrial and Commercial Bank of China Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_181.xlsx", "Industrial Bank of Korea"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_111.xlsx", "Jalgaon Janata Sahkari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_81.xlsx", "Jammu and Kashmir Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_176.xlsx", "Janakalyan Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_225.xlsx", "Jana Small Finance Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_157.xlsx", "Janaseva Sahakari Bank (Borivli) Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_42.xlsx", "Janaseva Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_112.xlsx", "Janata Sahakari Bank Limited (Pune)"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_272.xlsx", "Janatha Seva Cooperative Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_219.xlsx", "Jio Payments Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_145.xlsx", "JP Morgan Chase Bank NA"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_297.xlsx", "JSC VTB Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_113.xlsx", "Kallappanna Awade Ichalkaranji Janata Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_82.xlsx", "Kalupur Commercial Cooperative Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_44.xlsx", "Karnataka Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_260.xlsx", "Karnataka Grameena Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_45.xlsx", "Karur Vysya Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_184.xlsx", "KEB Hana Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_170.xlsx", "Kerala Gramin Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_261.xlsx", "Kookmin Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_46.xlsx", "Kotak Mahindra Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_191.xlsx", "Maharashtra Gramin Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_48.xlsx", "Maharashtra State Cooperative Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_239.xlsx", "Mahesh Sahakari Bank Limited Pune"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_49.xlsx", "MashreqBank PSC"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_50.xlsx", "Mizuho Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_264.xlsx", "Model Co-operative Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_226.xlsx", "MUFG Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_123.xlsx", "Nagpur Nagarik Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_223.xlsx", "National Bank for Agriculture and Rural Development"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_245.xlsx", "Nav Jeevan Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_51.xlsx", "New India Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_52.xlsx", "NKGSB Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_305.xlsx", "NONGHYUP Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_234.xlsx", "NSDL Payments Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_53.xlsx", "Nutan Nagarik Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_284.xlsx", "Pavana Sahakari Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/content/docs/IFCB2009_310.xlsx", "Pay Point India Network Private Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_205.xlsx", "Paytm Payments Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_221.xlsx", "PhonePe Private Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_116.xlsx", "Prime Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_190.xlsx", "PT Bank Maybank Indonesia TBK"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_58.xlsx", "Punjab and Sind Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_59.xlsx", "Punjab National Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_212.xlsx", "Qatar National Bank SAQ"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_117.xlsx", "Rabobank International"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_220.xlsx", "Rajarambapu Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_262.xlsx", "Rajarshi Shahu Sahakari Bank Limited, Pune"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_309.xlsx", "Rajasthan Gramin Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_159.xlsx", "Rajgurunagar Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_60.xlsx", "Rajkot Nagrik Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_274.xlsx", "Rajnandgaon District Central Co-operative Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_88.xlsx", "RBL Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_61.xlsx", "Reserve Bank of India"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_186.xlsx", "Samarth Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_246.xlsx", "Sant Sopankaka Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_252.xlsx", "Saraspur Nagrik Cooperative Bank Limited, Saraspur"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_90.xlsx", "Saraswat Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_258.xlsx", "Satara Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_137.xlsx", "SBER Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_235.xlsx", "SBM Bank India Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_166.xlsx", "Shikshak Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_62.xlsx", "Shinhan Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_289.xlsx", "Shivalik Small Finance Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_136.xlsx", "Shri Chhatrapati Rajashri Shahu Urban Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_236.xlsx", "Shri Veershaiv Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_286.xlsx", "Shree Kadi Nagarik Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_308.xlsx", "Slice Small Finance Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_282.xlsx", "Smriti Nagrik Sahakari Bank Maryadit"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_233.xlsx", "Sir M Visvesvaraya Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_63.xlsx", "Societe Generale"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_153.xlsx", "Solapur Janata Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_64.xlsx", "South Indian Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_273.xlsx", "Sree Charan Souhardha Cooperative Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_65.xlsx", "Standard Chartered Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_68.xlsx", "State Bank of India"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_265.xlsx", "Suco Souharda Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_142.xlsx", "Sumitomo Mitsui Banking Corporation"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_179.xlsx", "Surat National Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_201.xlsx", "Suryoday Small Finance Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_129.xlsx", "Sutex Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_74.xlsx", "Tamilnad Mercantile Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_306.xlsx", "Telangana Grameena Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_196.xlsx", "Telangana State Coop Apex Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_203.xlsx", "Textile Traders Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_298.xlsx", "The Adarsh Cooperative Urban Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_244.xlsx", "The Ajara Urban Cooperative Bank Limited, Ajara"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_119.xlsx", "The A.P. Mahesh Cooperative Urban Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_281.xlsx", "The Akola Urban Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_303.xlsx", "The Akola-Washim District Central Cooperative Bank Ltd., Akola"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_277.xlsx", "The Ahmednagar District Central Co-Operative Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_101.xlsx", "The Andhra Pradesh State Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_75.xlsx", "The Bank of Nova Scotia"),
    ("https://rbidocs.rbi.org.in/rdocs/content/docs/IFCB2009_275.xlsx", "The Banaskantha Mercantile Cooperative Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_199.xlsx", "The Baramati Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_292.xlsx", "The Burdwan Central Co-operative Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_307.xlsx", "The Clearing Corporation of India Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_296.xlsx", "The Cooperative Bank of Rajkot Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_78.xlsx", "The Cosmos Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_158.xlsx", "The Delhi State Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_146.xlsx", "The Gadchiroli District Central Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_311.xlsx", "The Gayatri Co-Operative Urban Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_80.xlsx", "The Greater Bombay Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_120.xlsx", "The Gujarat State Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_167.xlsx", "The HASTI Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_149.xlsx", "The Jalgaon Peopels Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_288.xlsx", "The Kalyan Janata Sahakari Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_124.xlsx", "The Kangra Central Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_164.xlsx", "The Kangra Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_102.xlsx", "The Karad Urban Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_83.xlsx", "The Karanataka State Cooperative Apex Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_248.xlsx", "The Kerala State Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_270.xlsx", "The Kolhapur Urban Co-op Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_148.xlsx", "The Kurmanchal Nagar Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/content/docs/IFCB2009_276.xlsx", "The Malad Sahakari Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_285.xlsx", "The Meghalaya Co-operative Apex Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_86.xlsx", "The Mehsana Urban Cooperative Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_114.xlsx", "The Mumbai District Central Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_255.xlsx", "The Muslim Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_122.xlsx", "The Municipal Cooperative Bank Limited, Mumbai"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_87.xlsx", "The Nainital Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_104.xlsx", "The Nasik Merchants Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_197.xlsx", "The Navnirman Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_268.xlsx", "The Nawanagar Cooperative Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_249.xlsx", "The Nilambur Cooperative Urban Bank Limited, Nilambur"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_256.xlsx", "The Odisha State Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_185.xlsx", "The Pandharpur Urban Cooperative Bank Limited, Pandharpur"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_267.xlsx", "The Punjab State Cooperative Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_125.xlsx", "The Rajasthan State Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_278.xlsx", "The Satara District Central Cooperative Bank Ltd"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_91.xlsx", "The Shamrao Vithal Cooperative Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_206.xlsx", "The Sindhudurg District Central Coop Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_126.xlsx", "The Surat District Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_92.xlsx", "The Surath Peoples Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_93.xlsx", "The Tamil Nadu State Apex Cooperative Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_118.xlsx", "The Thane Bharat Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_144.xlsx", "The Thane District Central Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_263.xlsx", "The Udaipur Urban Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_243.xlsx", "The Urban Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_135.xlsx", "The Varachha Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_247.xlsx", "The Vijay Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_127.xlsx", "The Vishweshwar Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_95.xlsx", "The West Bengal State Cooperative Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_165.xlsx", "The Zoroastrian Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_177.xlsx", "TJSB Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_138.xlsx", "Tumkur Grain Merchants Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_301.xlsx", "UBS AG"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_96.xlsx", "UCO Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_198.xlsx", "Ujjivan Small Finance Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_97.xlsx", "Union Bank of India"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_155.xlsx", "United Overseas Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_290.xlsx", "Unity Small finance Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_291.xlsx", "Urban Co operative Bank Limited Bareilly"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_202.xlsx", "Utkarsh Small Finance Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_257.xlsx", "Uttar Pradesh Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_302.xlsx", "Uttarakhand State Cooperative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_230.xlsx", "Vasai Janata Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_139.xlsx", "Vasai Vikas Sahakari Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_299.xlsx", "Vikas Souharda Co-operative Bank Limited"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_128.xlsx", "Woori Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_100.xlsx", "Yes Bank"),
    ("https://rbidocs.rbi.org.in/rdocs/Content/DOCs/IFCB2009_156.xlsx", "Zila Sahakri Bank Limited Ghaziabad")
]

def download_file(url, filename):
    """Download a file from URL to specified filename."""
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        with open(filename, 'wb') as f:
            f.write(response.content)
        return True
    except Exception as e:
        print(f"Error downloading {filename}: {e}")
        return False

def read_excel_file(filepath, bank_name):
    """Read Excel file and add bank name column."""
    try:
        df = pd.read_excel(filepath)
        df['Bank_Name'] = bank_name
        return df
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
        return None

def main():
    output_dir = Path.home() / "rbi_neft_data"
    output_dir.mkdir(exist_ok=True)
    
    print(f"Starting download of {len(excel_urls)} Excel files...")
    
    all_dataframes = []
    successful_downloads = 0
    
    for i, (url, bank_name) in enumerate(excel_urls, 1):
        filename = output_dir / f"bank_{i:03d}.xlsx"
        
        print(f"[{i}/{len(excel_urls)}] Downloading {bank_name}...")
        
        if download_file(url, filename):
            df = read_excel_file(filename, bank_name)
            if df is not None:
                all_dataframes.append(df)
                successful_downloads += 1
        
        # Small delay to avoid overwhelming the server
        time.sleep(0.5)
    
    print(f"\nSuccessfully downloaded and read {successful_downloads} files")
    
    # Consolidate all dataframes
    if all_dataframes:
        print("\nConsolidating all data...")
        consolidated_df = pd.concat(all_dataframes, ignore_index=True)
        
        # Save to Excel
        output_file = output_dir / "consolidated_neft_data.xlsx"
        consolidated_df.to_excel(output_file, index=False)
        print(f"Consolidated data saved to: {output_file}")
        print(f"Total rows: {len(consolidated_df)}")
        print(f"Total columns: {len(consolidated_df.columns)}")
        
        # Save to CSV as well for easier viewing
        csv_file = output_dir / "consolidated_neft_data.csv"
        consolidated_df.to_csv(csv_file, index=False)
        print(f"Also saved as CSV: {csv_file}")
        
        # Print summary
        print("\nColumn names:")
        for col in consolidated_df.columns:
            print(f"  - {col}")
        
        print(f"\nBanks processed: {consolidated_df['Bank_Name'].nunique()}")
    else:
        print("No data to consolidate!")

if __name__ == "__main__":
    main()
