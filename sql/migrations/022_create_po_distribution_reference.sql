-- DBA handoff: preview first. Reference evidence is NOT confirmed invoice coding.
-- This does not apply/modify migration 021, prep tables, invoices or coding.
-- Native bundle-member LineAmount stays decimal(19,4); no new USD columns.
SET NOCOUNT ON;
SET XACT_ABORT ON;
DECLARE @ApplyChanges bit = 0;
IF DB_NAME()<>N'cict-ai-cus-sqldb' OR @@TRANCOUNT<>0 OR @ApplyChanges IS NULL
    THROW 51700, 'Use cict-ai-cus-sqldb outside a transaction with explicit preview/apply.', 1;
IF SCHEMA_ID(N'ref') IS NULL
    OR OBJECT_ID(N'capex.BundleCandidateMember',N'U') IS NULL
    OR OBJECT_ID(N'capex.Assessment',N'U') IS NULL
    OR OBJECT_ID(N'ref.AssessmentOutcomeCategory',N'U') IS NULL
    OR DATABASE_PRINCIPAL_ID(N'cict-ai-cus-capex-id') IS NULL
    THROW 51701, 'Existing reference schema, assessment, bundle members, categories and worker principal are required.', 1;
DECLARE @ExpectedCategories TABLE(CategoryCode nvarchar(64) NOT NULL PRIMARY KEY);
INSERT @ExpectedCategories VALUES
    (N'CAPEX'),(N'NUVOLO_RM'),(N'OPEX_BELOW_THRESHOLD'),(N'OPEX_BY_NATURE'),
    (N'CAPEX_POTENTIAL_BUNDLING'),(N'CAPEX_MISSING_SITE'),(N'ARO_TAG');
DECLARE @ExpectedColumns TABLE(
    ColumnName sysname,TypeName sysname,MaxLength smallint,Nullable bit,IsKey bit);
INSERT @ExpectedColumns VALUES
    (N'CountryRegion',N'nvarchar',200,0,1),(N'SourceSystem',N'nvarchar',256,0,1),
    (N'PONumber',N'nvarchar',256,0,1),(N'POLineNumber',N'nvarchar',256,0,1),
    (N'DistributionNumber',N'nvarchar',256,0,1),(N'ProjectId',N'nvarchar',256,1,0),
    (N'SiteId',N'nvarchar',256,1,0),(N'TaskCode',N'nvarchar',512,1,0),
    (N'BusinessUnit',N'nvarchar',200,1,0),(N'SourceFile',N'nvarchar',2048,0,0),
    (N'SourceRow',N'int',4,0,0),(N'SourceSha256',N'char',64,0,0);
BEGIN TRY
    BEGIN TRANSACTION;
    IF EXISTS (SELECT CategoryCode FROM ref.AssessmentOutcomeCategory WITH (TABLOCKX,HOLDLOCK)
               EXCEPT SELECT CategoryCode FROM @ExpectedCategories)
        OR EXISTS (SELECT CategoryCode FROM @ExpectedCategories
                   EXCEPT SELECT CategoryCode FROM ref.AssessmentOutcomeCategory)
        OR EXISTS (SELECT 1 FROM ref.AssessmentOutcomeCategory
                   WHERE CategoryCode<>N'CAPEX_POTENTIAL_BUNDLING' AND EnabledForDemo<>1)
        THROW 51702, 'Validate the existing seven-category catalog before enabling potential bundling.', 1;
    IF EXISTS (
        SELECT 1 FROM (VALUES(N'Quantity'),(N'UnitCost'),(N'LineAmount')) e(ColumnName)
        LEFT JOIN sys.columns c ON c.object_id=OBJECT_ID(N'capex.BundleCandidateMember')
            AND c.name=e.ColumnName
        WHERE c.column_id IS NULL OR TYPE_NAME(c.system_type_id)<>N'decimal'
            OR c.precision<>19 OR c.scale<>4 OR c.is_computed=1
            OR (e.ColumnName=N'LineAmount' AND c.is_nullable<>0))
        THROW 51703, 'Bundle member amounts must match decimal(19,4) schema; no currency/amount changes authorized.', 1;
    IF EXISTS (
        SELECT 1 FROM sys.columns WHERE object_id=OBJECT_ID(N'capex.Assessment')
            AND name=N'PoDistributionReviewJson'
            AND (TYPE_NAME(system_type_id)<>N'nvarchar' OR max_length<>-1 OR is_nullable<>1 OR is_computed=1))
        THROW 51707, 'Existing distribution review JSON column differs; obtain DBA review.', 1;
    IF OBJECT_ID(N'ref.PurchaseOrderDistribution',N'U') IS NOT NULL
    BEGIN
        IF (SELECT COUNT(*) FROM sys.columns WHERE object_id=OBJECT_ID(N'ref.PurchaseOrderDistribution'))<>12
            OR EXISTS (
                SELECT 1 FROM @ExpectedColumns e LEFT JOIN sys.columns c
                    ON c.object_id=OBJECT_ID(N'ref.PurchaseOrderDistribution') AND c.name=e.ColumnName
                WHERE c.column_id IS NULL OR TYPE_NAME(c.system_type_id)<>e.TypeName
                    OR c.max_length<>e.MaxLength OR c.is_nullable<>e.Nullable
                    OR c.is_identity=1 OR c.is_computed=1
                    OR (e.IsKey=1 AND c.collation_name<>N'Latin1_General_100_BIN2'))
            THROW 51704, 'Existing PO distribution table differs; obtain DBA review, never overwrite it.', 1;
        IF NOT EXISTS (
            SELECT 1 FROM sys.indexes i WHERE i.object_id=OBJECT_ID(N'ref.PurchaseOrderDistribution')
                AND i.name=N'UQ_PurchaseOrderDistribution_SourceKey' AND i.is_unique=1
                AND i.type=2 AND i.is_disabled=0 AND i.has_filter=0
                AND (SELECT STRING_AGG(CONVERT(nvarchar(max),c.name),N',')
                            WITHIN GROUP (ORDER BY ic.key_ordinal)
                     FROM sys.index_columns ic JOIN sys.columns c
                         ON c.object_id=ic.object_id AND c.column_id=ic.column_id
                     WHERE ic.object_id=i.object_id AND ic.index_id=i.index_id AND ic.key_ordinal>0)
                    =N'CountryRegion,SourceSystem,PONumber,POLineNumber,DistributionNumber')
            THROW 51705, 'Existing distribution unique nonclustered source key differs.', 1;
    END;
    SELECT CASE WHEN @ApplyChanges=0 THEN N'PREVIEW_ONLY' ELSE N'APPLY_REQUESTED' END AS Result,
        N'ref.PurchaseOrderDistribution' AS ReferenceTable,
        N'SourceSystem = exact System_Name:System_Key; key max 1224 bytes, nonclustered limit 1700.' AS IdentityRule,
        N'No overwrite, retirement, PO commitment totals or confirmed invoice coding.' AS Boundary;
    SELECT N'Quantity/UnitCost become nullable; provided values must be positive; native LineAmount unchanged.' AS ProposedMemberChange,
        (SELECT COUNT_BIG(*) FROM capex.BundleCandidateMember
         WHERE Quantity<=0 OR UnitCost<=0 OR LineAmount<0) AS ExistingInvalidMembers;
    SELECT N'capex.Assessment.PoDistributionReviewJson nvarchar(max) NULL, ISJSON check, worker UPDATE on this column only.' AS ProposedEvidenceStore;
    SELECT CategoryCode,EnabledForDemo AS CurrentlyEnabled,
        CASE WHEN CategoryCode=N'CAPEX_POTENTIAL_BUNDLING' THEN N'Enable review only; never automatic capitalization'
             ELSE N'Unchanged' END AS ProposedChange
    FROM ref.AssessmentOutcomeCategory ORDER BY CategoryCode;
    IF @ApplyChanges=0
    BEGIN
        ROLLBACK TRANSACTION;
        RETURN;
    END;
    IF EXISTS (SELECT 1 FROM capex.BundleCandidateMember WITH (TABLOCKX,HOLDLOCK)
               WHERE Quantity<=0 OR UnitCost<=0 OR LineAmount<0)
        THROW 51706, 'Existing nonpositive quantity/unit cost blocks apply; no facts will be rewritten.', 1;
    IF OBJECT_ID(N'ref.PurchaseOrderDistribution',N'U') IS NULL
        EXEC(N'CREATE TABLE ref.PurchaseOrderDistribution (
            CountryRegion nvarchar(100) COLLATE Latin1_General_100_BIN2 NOT NULL,
            SourceSystem nvarchar(128) COLLATE Latin1_General_100_BIN2 NOT NULL,
            PONumber nvarchar(128) COLLATE Latin1_General_100_BIN2 NOT NULL,
            POLineNumber nvarchar(128) COLLATE Latin1_General_100_BIN2 NOT NULL,
            DistributionNumber nvarchar(128) COLLATE Latin1_General_100_BIN2 NOT NULL,
            ProjectId nvarchar(128) NULL,SiteId nvarchar(128) NULL,
            TaskCode nvarchar(256) NULL,BusinessUnit nvarchar(100) NULL,
            SourceFile nvarchar(1024) NOT NULL,SourceRow int NOT NULL,SourceSha256 char(64) NOT NULL,
            CONSTRAINT UQ_PurchaseOrderDistribution_SourceKey UNIQUE NONCLUSTERED
                (CountryRegion,SourceSystem,PONumber,POLineNumber,DistributionNumber),
            CONSTRAINT CK_PurchaseOrderDistribution_Source CHECK (
                CountryRegion IN (N''US'',N''CA'') AND LEN(SourceSystem)>0 AND LEN(PONumber)>0
                AND LEN(POLineNumber)>0 AND LEN(DistributionNumber)>0 AND LEN(SourceFile)>0
                AND SourceRow>0 AND SourceSha256 COLLATE Latin1_General_100_BIN2 NOT LIKE ''%[^0-9a-f]%'')
        );');
    ALTER TABLE capex.BundleCandidateMember ALTER COLUMN Quantity decimal(19,4) NULL;
    ALTER TABLE capex.BundleCandidateMember ALTER COLUMN UnitCost decimal(19,4) NULL;
    IF OBJECT_ID(N'capex.CK_BundleCandidateMember_Amounts',N'C') IS NOT NULL
        ALTER TABLE capex.BundleCandidateMember DROP CONSTRAINT CK_BundleCandidateMember_Amounts;
    ALTER TABLE capex.BundleCandidateMember WITH CHECK ADD CONSTRAINT CK_BundleCandidateMember_Amounts
        CHECK ((Quantity IS NULL OR Quantity>0) AND (UnitCost IS NULL OR UnitCost>0) AND LineAmount>=0);
    IF COL_LENGTH(N'capex.Assessment',N'PoDistributionReviewJson') IS NULL
        EXEC(N'ALTER TABLE capex.Assessment ADD PoDistributionReviewJson nvarchar(max) NULL;');
    IF OBJECT_ID(N'capex.CK_Assessment_PoDistributionReviewJson',N'C') IS NOT NULL
        EXEC(N'ALTER TABLE capex.Assessment DROP CONSTRAINT CK_Assessment_PoDistributionReviewJson;');
    EXEC(N'ALTER TABLE capex.Assessment WITH CHECK ADD CONSTRAINT CK_Assessment_PoDistributionReviewJson
        CHECK (PoDistributionReviewJson IS NULL OR ISJSON(PoDistributionReviewJson)=1);');
    EXEC(N'ALTER TABLE capex.Assessment WITH CHECK CHECK CONSTRAINT CK_Assessment_PoDistributionReviewJson;');
    UPDATE ref.AssessmentOutcomeCategory
    SET EnabledForDemo=1,
        DecisionCriteria=N'Supported common task/asset class, site and project may warrant potential bundling review. PO distributions are reference evidence, not confirmed invoice coding. Never add PO commitments to invoice expenditure; no automatic capitalization or group threshold inference.',
        ReviewConsiderations=N'Review actual invoice evidence, attribution and applicable policy independently; missing quantity/unit price stay unknown. Multiple PO distributions remain distinct evidence.',
        SuggestedAction=N'Review required; potential grouping is not approval to capitalize.'
    WHERE CategoryCode=N'CAPEX_POTENTIAL_BUNDLING';
    EXEC(N'GRANT SELECT ON OBJECT::ref.PurchaseOrderDistribution TO [cict-ai-cus-capex-id];');
    EXEC(N'GRANT UPDATE (PoDistributionReviewJson) ON OBJECT::capex.Assessment TO [cict-ai-cus-capex-id];');
    COMMIT TRANSACTION;
    SELECT N'APPLIED' AS Result,N'Reference table/read grant and review-only potential bundling enabled; no invoice or PO-line updates.' AS Boundary;
END TRY
BEGIN CATCH
    IF XACT_STATE()<>0 ROLLBACK TRANSACTION;
    THROW;
END CATCH;
