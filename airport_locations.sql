ALTER TABLE [dbo].[Airport_source$]
ADD Latitude  FLOAT NULL,
    Longitude FLOAT NULL;

ALTER TABLE [dbo].[Airport_destination$]
ADD Latitude  FLOAT NULL,
    Longitude FLOAT NULL;

SELECT * FROM dbo.Airport_destination$
SELECT * FROM dbo.Airport_source$


USE VuelosDB;
GO

/* ——————————————————————————————————————
   1) Orígenes (Airport_source$)
   —————————————————————————————————————— */
UPDATE dbo.[Airport_source$]
SET Latitude  = 25.7817,  -- Saidpur Airport
    Longitude = 89.2442
WHERE Source_ID = 'Source_1';
GO

UPDATE dbo.[Airport_source$]
SET Latitude  = 24.8942,  -- Osmani Intl, Sylhet
    Longitude = 91.8668
WHERE Source_ID = 'Source_2';
GO

UPDATE dbo.[Airport_source$]
SET Latitude  = 23.1125,  -- Barisal Airport
    Longitude = 89.2967
WHERE Source_ID = 'Source_3';
GO

UPDATE dbo.[Airport_source$]
SET Latitude  = 23.1833,  -- Jessore Airport
    Longitude = 89.1833
WHERE Source_ID = 'Source_4';
GO

UPDATE dbo.[Airport_source$]
SET Latitude  = 23.8436,  -- Hazrat Shahjalal Intl, Dhaka
    Longitude = 90.3978
WHERE Source_ID = 'Source_5';
GO

UPDATE dbo.[Airport_source$]
SET Latitude  = 21.4606,  -- Cox’s Bazar Airport
    Longitude = 91.9619
WHERE Source_ID = 'Source_6';
GO

UPDATE dbo.[Airport_source$]
SET Latitude  = 22.2491,  -- Shah Amanat Intl, Chittagong
    Longitude = 91.8133
WHERE Source_ID = 'Source_7';
GO

UPDATE dbo.[Airport_source$]
SET Latitude  = 24.1469,  -- Shah Makhdum Intl, Rajshahi
    Longitude = 88.6041
WHERE Source_ID = 'Source_8';
GO


/* ——————————————————————————————————————
   2) Destinos (Airport_destination$)
   —————————————————————————————————————— */
UPDATE dbo.[Airport_destination$]
SET Latitude  = 22.2491,  -- CGP: Shah Amanat Intl, Chittagong
    Longitude = 91.8133
WHERE destination_ID = 'Destino_1';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 23.8436,  -- DAC: Hazrat Shahjalal Intl, Dhaka
    Longitude = 90.3978
WHERE destination_ID = 'Destino_10';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 23.1125,  -- BZL: Barisal Airport
    Longitude = 89.2967
WHERE destination_ID = 'Destino_11';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 23.1833,  -- JSR: Jessore Airport
    Longitude = 89.1833
WHERE destination_ID = 'Destino_12';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 25.7817,  -- SPD: Saidpur Airport
    Longitude = 89.2442
WHERE destination_ID = 'Destino_13';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 43.6777,  -- YYZ: Toronto Pearson Intl
    Longitude = -79.6248
WHERE destination_ID = 'Destino_14';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 13.6899996,  -- BKK: Suvarnabhumi Airport, Bangkok
    Longitude = 100.750112
WHERE destination_ID = 'Destino_15';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 40.6413,  -- JFK: John F. Kennedy Intl, New York
    Longitude = -73.7781
WHERE destination_ID = 'Destino_16';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 25.2532,  -- DXB: Dubai Intl
    Longitude = 55.3657
WHERE destination_ID = 'Destino_17';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 25.2611,  -- DOH: Hamad Intl, Doha
    Longitude = 51.5651
WHERE destination_ID = 'Destino_18';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 24.8942,  -- ZYL: Osmani Intl, Sylhet
    Longitude = 91.8668
WHERE destination_ID = 'Destino_19';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 51.4700,  -- LHR: London Heathrow
    Longitude = -0.4543
WHERE destination_ID = 'Destino_2';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 1.3644,  -- SIN: Singapore Changi
    Longitude = 103.9915
WHERE destination_ID = 'Destino_20';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 24.1469,  -- RJH: Shah Makhdum Intl, Rajshahi
    Longitude = 88.6041
WHERE destination_ID = 'Destino_3';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 40.9769,  -- IST: Istanbul Airport
    Longitude = 28.8146
WHERE destination_ID = 'Destino_4';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 2.7456,  -- KUL: Kuala Lumpur Intl
    Longitude = 101.7096
WHERE destination_ID = 'Destino_5';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 22.6547,  -- CCU: Netaji Subhas Chandra Bose Intl, Kolkata
    Longitude = 88.4467
WHERE destination_ID = 'Destino_6';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 21.4606,  -- CXB: Cox’s Bazar Airport
    Longitude = 91.9619
WHERE destination_ID = 'Destino_7';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 28.5665,  -- DEL: Indira Gandhi Intl, Delhi
    Longitude = 77.1031
WHERE destination_ID = 'Destino_8';
GO

UPDATE dbo.[Airport_destination$]
SET Latitude  = 21.6796,  -- JED: King Abdulaziz Intl, Jeddah
    Longitude = 39.1563
WHERE destination_ID = 'Destino_9';
GO

SELECT * FROM dbo.Airport_destination$

SELECT * FROM dbo.['The Flights$']
WHERE CONVERT(date, dbo.['The Flights$'].[Departure Date & Time]) = '27/07/2025'


ALTER TABLE dbo.fares$ ALTER COLUMN [Base Fare (BDT)] float;
ALTER TABLE dbo.['The Flights$'] ALTER COLUMN [Duration (hrs)] float;
ALTER TABLE dbo.['The Flights$'] ALTER COLUMN [Days Before Departure] int;


USE VuelosDB;
GO

/* ——————————————————————————————————————
   1) THE FLIGHTS$: convertir texto a tipos adecuados
   —————————————————————————————————————— */
ALTER TABLE dbo.['The Flights$']
  ALTER COLUMN [Departure Date & Time] DATETIME2 NULL;
GO
ALTER TABLE dbo.['The Flights$']
  ALTER COLUMN [Arrival Date & Time]   DATETIME2 NULL;
GO
ALTER TABLE dbo.['The Flights$']
  ALTER COLUMN [Duration (hrs)]        FLOAT NULL;
GO
ALTER TABLE dbo.['The Flights$']
  ALTER COLUMN [Days Before Departure] INT NULL;
GO

/* ——————————————————————————————————————
   2) FARES$: convertir tarifas a DECIMAL(12,2)
   —————————————————————————————————————— */
ALTER TABLE dbo.[fares$]
  ALTER COLUMN [Total Fare (BDT)]      DECIMAL(12,2) NULL;
GO
ALTER TABLE dbo.[fares$]
  ALTER COLUMN [Base Fare (BDT)]       DECIMAL(12,2) NULL;
GO
ALTER TABLE dbo.[fares$]
  ALTER COLUMN [Tax & Surcharge (BDT)] DECIMAL(12,2) NULL;
GO

