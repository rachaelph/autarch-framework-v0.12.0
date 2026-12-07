-- Run as the approved SQL administrator through the existing private SQL access path.
-- Source-only prerequisite; no new tables, permissions, classifications or events.
-- Facts: original invoice 001413, independently reconciled supporting PO FWKD7260914.
SET NOCOUNT ON;
SET XACT_ABORT ON;

IF DB_NAME() <> N'cict-ai-cus-sqldb'
    THROW 51630, 'Run only in cict-ai-cus-sqldb.', 1;
IF @@TRANCOUNT <> 0
    THROW 51631, 'Run outside an existing transaction.', 1;
IF OBJECT_ID(N'prep.Invoice', N'U') IS NULL
    OR COL_LENGTH(N'prep.Invoice', N'NuvoloWorkOrderNo') IS NULL
    THROW 51632, 'Existing invoice schema is required; this query creates no tables.', 1;

DECLARE @InvoiceID nvarchar(128) = N'0c4c3cb2-0879-4025-b67b-3859ad2a4d84';
DECLARE @SourceRunID nvarchar(128) = N'33138dd5-3266-41c7-b639-5568da461114';

BEGIN TRY
    BEGIN TRANSACTION;

    IF EXISTS (
        SELECT 1 FROM sys.triggers
        WHERE parent_id = OBJECT_ID(N'prep.Invoice') AND is_disabled = 0
    )
        THROW 51633, 'Review enabled invoice-table triggers before loading; nothing was loaded.', 1;

    IF EXISTS (
        SELECT 1 FROM prep.Invoice WITH (UPDLOCK, HOLDLOCK)
        WHERE VendorID = N'19TRANSP' AND InvoiceNumber = N'001413'
            AND InvoiceID <> @InvoiceID
    )
        THROW 51634, 'The source vendor/invoice already has a different identity; reconcile before loading.', 1;

    IF EXISTS (
        SELECT 1 FROM prep.Invoice WITH (UPDLOCK, HOLDLOCK)
        WHERE InvoiceID = @InvoiceID AND (
            InvoiceNumber <> N'001413' OR InvoiceDate <> CONVERT(date, '20260419', 112)
            OR VendorID <> N'19TRANSP' OR VendorName <> N'TRANSPAL INC'
            OR InvoiceCurrency <> 'CAD' OR InvoiceTotal <> CONVERT(decimal(19,4), 1072.43)
            OR PONumber IS NOT NULL OR CountryRegion <> N'CA' OR SourceSystem <> N'ABBYY'
            OR HasLineItems <> 1
            OR (NuvoloWorkOrderNo IS NOT NULL AND NuvoloWorkOrderNo <> N'7260914')
        )
    )
        THROW 51635, 'Existing invoice conflicts with verified source facts; no data was overwritten.', 1;

    IF NOT EXISTS (
        SELECT 1 FROM prep.Invoice WITH (UPDLOCK, HOLDLOCK) WHERE InvoiceID = @InvoiceID
    )
    BEGIN
        INSERT INTO prep.Invoice (
            InvoiceID, InvoiceNumber, InvoiceDate, VendorID, VendorName, InvoiceCurrency,
            InvoiceTotal, PONumber, CountryRegion, SourceSystem, NuvoloWorkOrderNo,
            HasLineItems, RunID, LoadedAtUtc
        )
        VALUES (
            @InvoiceID, N'001413', CONVERT(date, '20260419', 112), N'19TRANSP', N'TRANSPAL INC',
            'CAD', CONVERT(decimal(19,4), 1072.43), NULL, N'CA', N'ABBYY', N'7260914',
            1, @SourceRunID, SYSUTCDATETIME()
        );
    END;

    IF (SELECT COUNT(*) FROM prep.Invoice WHERE InvoiceID = @InvoiceID) <> 1
        THROW 51636, 'Expected exactly one source invoice header; nothing was committed.', 1;

    COMMIT TRANSACTION;
    SELECT N'NUVOLO_SOURCE_HEADER_READY' AS LoadStatus,
        InvoiceID, InvoiceNumber, InvoiceCurrency, InvoiceTotal, NuvoloWorkOrderNo
    FROM prep.Invoice WHERE InvoiceID = @InvoiceID;
END TRY
BEGIN CATCH
    IF XACT_STATE() <> 0 ROLLBACK TRANSACTION;
    THROW;
END CATCH;
