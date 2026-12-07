-- Generate with python -m tools.build_po_distribution_load --context <audited-json> --output-dir <external-directory>.
-- Standalone preview query: no SQLCMD includes, Azure calls or automatic execution.
-- Apply migration 022 separately after review. This load is insert-only reference evidence.
-- Never writes invoices, invoice coding, projects, PO lines, bundle members or financial amounts.
SET NOCOUNT ON;
SET XACT_ABORT ON;
DECLARE @ApplyChanges bit = 0;
-- BEGIN GENERATED SOURCE PAYLOAD
DECLARE @Payload nvarchar(max) = N'{}';
-- END GENERATED SOURCE PAYLOAD
IF DB_NAME()<>N'cict-ai-cus-sqldb' OR @@TRANCOUNT<>0 OR @ApplyChanges IS NULL
    OR ISNULL(ISJSON(@Payload),0)<>1
    OR ISNULL(TRY_CONVERT(int,JSON_VALUE(@Payload,'$.schemaVersion')),-1)<>1
    OR JSON_QUERY(@Payload,'$.distributions') IS NULL
    OR NOT EXISTS (SELECT 1 FROM OPENJSON(@Payload,'$.sourceFiles'))
    THROW 51720, 'Generate the populated distribution query and use the target database outside a transaction.', 1;
DROP TABLE IF EXISTS #Distributions;
DROP TABLE IF EXISTS #DistributionIssues;
CREATE TABLE #DistributionIssues (Reason nvarchar(2000) NOT NULL);
CREATE TABLE #Distributions (
    CountryRegion nvarchar(max) COLLATE Latin1_General_100_BIN2,
    SourceSystem nvarchar(max) COLLATE Latin1_General_100_BIN2,
    PONumber nvarchar(max) COLLATE Latin1_General_100_BIN2,
    POLineNumber nvarchar(max) COLLATE Latin1_General_100_BIN2,
    DistributionNumber nvarchar(max) COLLATE Latin1_General_100_BIN2,
    ProjectId nvarchar(max),SiteId nvarchar(max),TaskCode nvarchar(max),BusinessUnit nvarchar(max),
    SourceFile nvarchar(max),SourceRow int,SourceSha256 nvarchar(max));
INSERT #Distributions SELECT * FROM OPENJSON(@Payload,'$.distributions') WITH (
    CountryRegion nvarchar(max),SourceSystem nvarchar(max),PONumber nvarchar(max),
    POLineNumber nvarchar(max),DistributionNumber nvarchar(max),ProjectId nvarchar(max),
    SiteId nvarchar(max),TaskCode nvarchar(max),BusinessUnit nvarchar(max),
    SourceFile nvarchar(max),SourceRow int,SourceSha256 nvarchar(max));
INSERT #DistributionIssues
SELECT N'Invalid distribution key, source fact length, country or provenance.'
FROM #Distributions WHERE CountryRegion IS NULL OR CountryRegion NOT IN (N'US',N'CA')
    OR NULLIF(SourceSystem,N'') IS NULL OR DATALENGTH(SourceSystem)>256
    OR NULLIF(PONumber,N'') IS NULL OR DATALENGTH(PONumber)>256
    OR NULLIF(POLineNumber,N'') IS NULL OR DATALENGTH(POLineNumber)>256
    OR NULLIF(DistributionNumber,N'') IS NULL OR DATALENGTH(DistributionNumber)>256
    OR DATALENGTH(ProjectId)>256 OR DATALENGTH(SiteId)>256
    OR DATALENGTH(TaskCode)>512 OR DATALENGTH(BusinessUnit)>200
    OR NULLIF(SourceFile,N'') IS NULL OR DATALENGTH(SourceFile)>2048
    OR SourceRow IS NULL OR SourceRow<=0 OR SourceSha256 IS NULL
    OR DATALENGTH(SourceSha256)<>128
    OR SourceSha256 COLLATE Latin1_General_100_BIN2 LIKE N'%[^0-9a-f]%'
    OR CHARINDEX(N':',SourceSystem)<=1
    OR CHARINDEX(N':',SourceSystem)=LEN(SourceSystem)
    OR CHARINDEX(N':',SourceSystem,CHARINDEX(N':',SourceSystem)+1)>0;
INSERT #DistributionIssues
SELECT N'Duplicate distribution composite source key; batch blocked.'
FROM #Distributions GROUP BY CountryRegion,SourceSystem,PONumber,POLineNumber,DistributionNumber
HAVING COUNT(*)>1;
INSERT #DistributionIssues
SELECT N'Allocation provenance does not match sourceFiles country/file/SHA-256.'
FROM #Distributions s WHERE NOT EXISTS (
    SELECT 1 FROM OPENJSON(@Payload,'$.sourceFiles') WITH (
        country nvarchar(max),fileName nvarchar(max),sha256 nvarchar(max)) f
    WHERE CONVERT(varbinary(max),f.country)=CONVERT(varbinary(max),s.CountryRegion)
        AND CONVERT(varbinary(max),f.fileName)=CONVERT(varbinary(max),s.SourceFile)
        AND CONVERT(varbinary(max),LOWER(f.sha256))=CONVERT(varbinary(max),s.SourceSha256));
-- SQL string comparisons pad trailing spaces even with BIN2. Do not merge such identities.
INSERT #DistributionIssues
SELECT N'Boundary whitespace in key or facts; obtain an audited source.'
FROM #Distributions s CROSS APPLY (VALUES
    (s.CountryRegion),(s.SourceSystem),(s.PONumber),(s.POLineNumber),(s.DistributionNumber),
    (s.ProjectId),(s.SiteId),(s.TaskCode),(s.BusinessUnit),(s.SourceFile)) v(Value)
WHERE DATALENGTH(v.Value)<>DATALENGTH(TRIM(v.Value COLLATE Latin1_General_100_BIN2));
IF OBJECT_ID(N'ref.PurchaseOrderDistribution',N'U') IS NULL
BEGIN
    INSERT #DistributionIssues VALUES(N'Apply reviewed migration 022 before loading; target table not yet present.');
    SELECT * FROM #Distributions ORDER BY CountryRegion,SourceSystem,PONumber,POLineNumber,DistributionNumber;
    SELECT * FROM #DistributionIssues;
    SELECT N'PREVIEW_ONLY' AS Result,(SELECT COUNT_BIG(*) FROM #Distributions) AS SourceCandidates,
        CAST(NULL AS bigint) AS NewCandidates,CAST(0 AS bigint) AS InsertedRows,
        (SELECT COUNT_BIG(*) FROM #DistributionIssues) AS Blockers,N'MIGRATION_022_REQUIRED' AS TargetStatus;
    IF @ApplyChanges=1 THROW 51721, 'Distribution target missing; no writes.', 1;
    RETURN;
END;
DECLARE @ExpectedColumns TABLE(ColumnName sysname,TypeName sysname,MaxLength smallint,Nullable bit,IsKey bit);
INSERT @ExpectedColumns VALUES
    (N'CountryRegion',N'nvarchar',200,0,1),(N'SourceSystem',N'nvarchar',256,0,1),
    (N'PONumber',N'nvarchar',256,0,1),(N'POLineNumber',N'nvarchar',256,0,1),
    (N'DistributionNumber',N'nvarchar',256,0,1),(N'ProjectId',N'nvarchar',256,1,0),
    (N'SiteId',N'nvarchar',256,1,0),(N'TaskCode',N'nvarchar',512,1,0),
    (N'BusinessUnit',N'nvarchar',200,1,0),(N'SourceFile',N'nvarchar',2048,0,0),
    (N'SourceRow',N'int',4,0,0),(N'SourceSha256',N'char',64,0,0);
IF (SELECT COUNT(*) FROM sys.columns WHERE object_id=OBJECT_ID(N'ref.PurchaseOrderDistribution'))<>12
    OR EXISTS (
        SELECT 1 FROM @ExpectedColumns e LEFT JOIN sys.columns c
            ON c.object_id=OBJECT_ID(N'ref.PurchaseOrderDistribution') AND c.name=e.ColumnName
        WHERE c.column_id IS NULL OR TYPE_NAME(c.system_type_id)<>e.TypeName
            OR c.max_length<>e.MaxLength OR c.is_nullable<>e.Nullable OR c.is_computed=1 OR c.is_identity=1
            OR (e.IsKey=1 AND c.collation_name<>N'Latin1_General_100_BIN2'))
    OR NOT EXISTS (
        SELECT 1 FROM sys.indexes i WHERE i.object_id=OBJECT_ID(N'ref.PurchaseOrderDistribution')
            AND i.name=N'UQ_PurchaseOrderDistribution_SourceKey' AND i.is_unique=1
            AND i.type=2 AND i.is_disabled=0 AND i.has_filter=0
            AND (SELECT STRING_AGG(CONVERT(nvarchar(max),c.name),N',')
                        WITHIN GROUP (ORDER BY ic.key_ordinal)
                 FROM sys.index_columns ic JOIN sys.columns c
                     ON c.object_id=ic.object_id AND c.column_id=ic.column_id
                 WHERE ic.object_id=i.object_id AND ic.index_id=i.index_id AND ic.key_ordinal>0)
                =N'CountryRegion,SourceSystem,PONumber,POLineNumber,DistributionNumber')
    THROW 51724, 'Distribution schema/source identity key differs from migration 022; no writes.', 1;
-- Defer compilation until the target exists; preview also works before migration 022.
DECLARE @Engine nvarchar(max)=N'
DECLARE @NewRows bigint,@InsertedRows bigint=0;
DECLARE @InsertedKeys TABLE (
    CountryRegion nvarchar(100),SourceSystem nvarchar(128),PONumber nvarchar(128),
    POLineNumber nvarchar(128),DistributionNumber nvarchar(128));
BEGIN TRY
    BEGIN TRANSACTION;
    INSERT #DistributionIssues
    SELECT N''Existing distribution facts disagree (including NULL); never overwrite or retire.''
    FROM #Distributions s JOIN ref.PurchaseOrderDistribution t WITH (UPDLOCK,HOLDLOCK)
        ON t.CountryRegion=s.CountryRegion COLLATE Latin1_General_100_BIN2
        AND t.SourceSystem=s.SourceSystem COLLATE Latin1_General_100_BIN2
        AND t.PONumber=s.PONumber COLLATE Latin1_General_100_BIN2
        AND t.POLineNumber=s.POLineNumber COLLATE Latin1_General_100_BIN2
        AND t.DistributionNumber=s.DistributionNumber COLLATE Latin1_General_100_BIN2
    WHERE EXISTS (
        SELECT CONVERT(varbinary(max),t.CountryRegion),CONVERT(varbinary(max),t.SourceSystem),
            CONVERT(varbinary(max),t.PONumber),CONVERT(varbinary(max),t.POLineNumber),
            CONVERT(varbinary(max),t.DistributionNumber),
            CONVERT(varbinary(max),t.ProjectId),CONVERT(varbinary(max),t.SiteId),
            CONVERT(varbinary(max),t.TaskCode),CONVERT(varbinary(max),t.BusinessUnit)
        EXCEPT
        SELECT CONVERT(varbinary(max),s.CountryRegion),CONVERT(varbinary(max),s.SourceSystem),
            CONVERT(varbinary(max),s.PONumber),CONVERT(varbinary(max),s.POLineNumber),
            CONVERT(varbinary(max),s.DistributionNumber),
            CONVERT(varbinary(max),s.ProjectId),CONVERT(varbinary(max),s.SiteId),
            CONVERT(varbinary(max),s.TaskCode),CONVERT(varbinary(max),s.BusinessUnit));
    SELECT @NewRows=COUNT_BIG(*) FROM #Distributions s WHERE NOT EXISTS (
        SELECT 1 FROM ref.PurchaseOrderDistribution t WITH (UPDLOCK,HOLDLOCK)
        WHERE t.CountryRegion=s.CountryRegion COLLATE Latin1_General_100_BIN2
            AND t.SourceSystem=s.SourceSystem COLLATE Latin1_General_100_BIN2
            AND t.PONumber=s.PONumber COLLATE Latin1_General_100_BIN2
            AND t.POLineNumber=s.POLineNumber COLLATE Latin1_General_100_BIN2
            AND t.DistributionNumber=s.DistributionNumber COLLATE Latin1_General_100_BIN2);
    IF @ApplyChanges=1
    BEGIN
        IF EXISTS (SELECT 1 FROM #DistributionIssues)
        BEGIN
            SELECT * FROM #DistributionIssues;
            THROW 51722, ''Distribution blockers exist; no rows committed.'', 1;
        END;
        INSERT ref.PurchaseOrderDistribution
            (CountryRegion,SourceSystem,PONumber,POLineNumber,DistributionNumber,
             ProjectId,SiteId,TaskCode,BusinessUnit,SourceFile,SourceRow,SourceSha256)
        OUTPUT inserted.CountryRegion,inserted.SourceSystem,inserted.PONumber,
            inserted.POLineNumber,inserted.DistributionNumber INTO @InsertedKeys
        SELECT CountryRegion,SourceSystem,PONumber,POLineNumber,DistributionNumber,
            ProjectId,SiteId,TaskCode,BusinessUnit,SourceFile,SourceRow,SourceSha256
        FROM #Distributions s WHERE NOT EXISTS (
            SELECT 1 FROM ref.PurchaseOrderDistribution t
            WHERE t.CountryRegion=s.CountryRegion COLLATE Latin1_General_100_BIN2
                AND t.SourceSystem=s.SourceSystem COLLATE Latin1_General_100_BIN2
                AND t.PONumber=s.PONumber COLLATE Latin1_General_100_BIN2
                AND t.POLineNumber=s.POLineNumber COLLATE Latin1_General_100_BIN2
                AND t.DistributionNumber=s.DistributionNumber COLLATE Latin1_General_100_BIN2);
        SET @InsertedRows=@@ROWCOUNT;
        IF @InsertedRows<>@NewRows OR EXISTS (
            SELECT CONVERT(varbinary(max),CountryRegion),CONVERT(varbinary(max),SourceSystem),
                CONVERT(varbinary(max),PONumber),CONVERT(varbinary(max),POLineNumber),
                CONVERT(varbinary(max),DistributionNumber),CONVERT(varbinary(max),ProjectId),
                CONVERT(varbinary(max),SiteId),CONVERT(varbinary(max),TaskCode),CONVERT(varbinary(max),BusinessUnit)
            FROM #Distributions
            EXCEPT
            SELECT CONVERT(varbinary(max),CountryRegion),CONVERT(varbinary(max),SourceSystem),
                CONVERT(varbinary(max),PONumber),CONVERT(varbinary(max),POLineNumber),
                CONVERT(varbinary(max),DistributionNumber),CONVERT(varbinary(max),ProjectId),
                CONVERT(varbinary(max),SiteId),CONVERT(varbinary(max),TaskCode),CONVERT(varbinary(max),BusinessUnit)
            FROM ref.PurchaseOrderDistribution)
            THROW 51723, ''Distribution key/fact/count readback failed; rolling back.'', 1;
        IF EXISTS (
            SELECT 1 FROM @InsertedKeys k
            JOIN #Distributions s
                ON k.CountryRegion COLLATE Latin1_General_100_BIN2=s.CountryRegion
                AND k.SourceSystem COLLATE Latin1_General_100_BIN2=s.SourceSystem
                AND k.PONumber COLLATE Latin1_General_100_BIN2=s.PONumber
                AND k.POLineNumber COLLATE Latin1_General_100_BIN2=s.POLineNumber
                AND k.DistributionNumber COLLATE Latin1_General_100_BIN2=s.DistributionNumber
            JOIN ref.PurchaseOrderDistribution t
                ON t.CountryRegion=s.CountryRegion COLLATE Latin1_General_100_BIN2
                AND t.SourceSystem=s.SourceSystem COLLATE Latin1_General_100_BIN2
                AND t.PONumber=s.PONumber COLLATE Latin1_General_100_BIN2
                AND t.POLineNumber=s.POLineNumber COLLATE Latin1_General_100_BIN2
                AND t.DistributionNumber=s.DistributionNumber COLLATE Latin1_General_100_BIN2
            WHERE CONVERT(varbinary(max),t.SourceFile)<>CONVERT(varbinary(max),s.SourceFile)
                OR t.SourceRow<>s.SourceRow OR CONVERT(nvarchar(max),t.SourceSha256)
                    COLLATE Latin1_General_100_BIN2<>s.SourceSha256 COLLATE Latin1_General_100_BIN2)
            THROW 51725, ''New distribution provenance readback failed; rolling back.'', 1;
        COMMIT TRANSACTION;
    END;
    SELECT * FROM #Distributions ORDER BY CountryRegion,SourceSystem,PONumber,POLineNumber,DistributionNumber;
    SELECT * FROM #DistributionIssues;
    SELECT CASE WHEN @ApplyChanges=0 THEN N''PREVIEW_ONLY'' ELSE N''APPLIED'' END AS Result,
        (SELECT COUNT_BIG(*) FROM #Distributions) AS SourceCandidates,@NewRows AS NewCandidates,
        @InsertedRows AS InsertedRows,(SELECT COUNT_BIG(*) FROM #DistributionIssues) AS Blockers,
        N''Reference only: no invoice coding, financial sums, overwrites or retirement.'' AS Boundary;
    IF @ApplyChanges=0 ROLLBACK TRANSACTION;
END TRY
BEGIN CATCH
    IF XACT_STATE()<>0 ROLLBACK TRANSACTION;
    THROW;
END CATCH;';
EXEC sys.sp_executesql @Engine,N'@ApplyChanges bit',@ApplyChanges=@ApplyChanges;
