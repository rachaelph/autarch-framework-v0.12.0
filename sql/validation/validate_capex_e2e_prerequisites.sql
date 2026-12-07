-- SELECT-only prerequisite report. No workflow run ID or apply flag is needed.
-- Use the intended assessment date when evaluating policy/FX coverage.
-- All findings are returned in one final grid, including explicit query errors.
SET NOCOUNT ON;
DECLARE @PolicyAsOfDate date = CONVERT(date, SYSUTCDATETIME());
DECLARE @QueryErrors int = 0;
DECLARE @Report nvarchar(max) = N'[]', @ResultsJson nvarchar(max);

IF DB_NAME() <> N'cict-ai-cus-sqldb'
    THROW 51620, 'Run this report in cict-ai-cus-sqldb.', 1;

SET @ResultsJson = (SELECT DB_NAME() AS DatabaseName,
    USER_NAME() AS ConnectedDatabaseUser, @PolicyAsOfDate AS PolicyAsOfDate,
    SYSUTCDATETIME() AS CheckedAtUtc,
    N'Read-only prerequisites, not proof of a completed E2E run.' AS Scope
    FOR JSON PATH, INCLUDE_NULL_VALUES);
SET @Report = JSON_MODIFY(@Report, 'append $', JSON_QUERY((
    SELECT N'01_CONTEXT' AS ReportSection, N'RESULTS_REQUIRE_REVIEW' AS QueryStatus,
        JSON_QUERY(@ResultsJson) AS ResultsJson FOR JSON PATH, WITHOUT_ARRAY_WRAPPER)));

SET @ResultsJson = (SELECT expected.ObjectName,
    CASE WHEN OBJECT_ID(expected.ObjectName, expected.ObjectType) IS NULL
        THEN N'MISSING_OR_NOT_VISIBLE' ELSE N'PRESENT' END AS ObjectStatus
FROM (VALUES
    (N'prep.InvoicePackage', N'U'), (N'prep.InvoiceLine', N'U'), (N'prep.Invoice', N'U'),
    (N'pub.v1_InvoicePackage', N'V'), (N'prep.Site', N'U'), (N'prep.Project', N'U'),
    (N'prep.PurchaseOrder', N'U'), (N'prep.PurchaseOrderLine', N'U'),
    (N'pub.v1_TaskMaster', N'V'), (N'ref.assetClassMaster', N'U'),
    (N'ref.CapitalizationThreshold', N'U'), (N'ref.BudgetExchangeRate', N'U'),
    (N'ref.NeverCapitalizeException', N'U'), (N'ref.RepairMaintenanceIndicator', N'U'),
    (N'ref.AROIndicator', N'U'), (N'ref.AssessmentOutcomeCategory', N'U'),
    (N'task.TaskSuggestion', N'U'), (N'task.assetClassSuggestion', N'U'),
    (N'capex.AssessmentRun', N'U'), (N'capex.Assessment', N'U'),
    (N'pub.v1_Assessment', N'V'), (N'capex.InvoiceLineAmount', N'U'),
    (N'capex.BundleCandidateGroup', N'U'), (N'capex.BundleCandidateMember', N'U'),
    (N'capex.BundleDecision', N'U'), (N'capex.LlmShowcaseRun', N'U'),
    (N'mvp_review.imports', N'U'), (N'mvp_review.documents', N'U')
) AS expected(ObjectName, ObjectType)
ORDER BY expected.ObjectName FOR JSON PATH, INCLUDE_NULL_VALUES);
SET @Report = JSON_MODIFY(@Report, 'append $', JSON_QUERY((
    SELECT N'02_OBJECTS' AS ReportSection, N'RESULTS_REQUIRE_REVIEW' AS QueryStatus,
        JSON_QUERY(@ResultsJson) AS ResultsJson FOR JSON PATH, WITHOUT_ARRAY_WRAPPER)));

SET @ResultsJson = (SELECT expected.ObjectName, expected.ColumnName,
    CASE WHEN actual.column_id IS NULL THEN N'MISSING_OR_NOT_VISIBLE'
        ELSE N'PRESENT' END AS ColumnStatus,
    TYPE_NAME(actual.system_type_id) AS DataType, actual.is_nullable AS IsNullable
FROM (VALUES
    (N'capex.Assessment', N'CategorySuggestion'),
    (N'capex.Assessment', N'RepairMaintenanceFlag'),
    (N'capex.Assessment', N'AroFlag'),
    (N'capex.Assessment', N'PotentialTagsJson'),
    (N'capex.Assessment', N'NuvoloRiskFlag'),
    (N'prep.Invoice', N'NuvoloWorkOrderNo'),
    (N'task.TaskSuggestion', N'PotentialBundling'),
    (N'task.TaskSuggestion', N'PotentialTagsJson'),
    (N'task.assetClassSuggestion', N'PotentialBundling'),
    (N'task.assetClassSuggestion', N'PotentialTagsJson'),
    (N'ref.CapitalizationThreshold', N'IsActive'),
    (N'ref.CapitalizationThreshold', N'PolicyVersion'),
    (N'ref.CapitalizationThreshold', N'MinimumSiteAmount'),
    (N'capex.InvoiceLineAmount', N'OriginalCurrency'),
    (N'capex.InvoiceLineAmount', N'OriginalLineAmount'),
    (N'capex.InvoiceLineAmount', N'LineAmountUsd'),
    (N'capex.InvoiceLineAmount', N'ConversionStatus'),
    (N'capex.InvoiceLineAmount', N'PolicyAsOfDate'),
    (N'capex.InvoiceLineAmount', N'EvidenceJson')
) AS expected(ObjectName, ColumnName)
LEFT JOIN sys.columns AS actual
    ON actual.object_id = OBJECT_ID(expected.ObjectName) AND actual.name = expected.ColumnName
ORDER BY expected.ObjectName, expected.ColumnName FOR JSON PATH, INCLUDE_NULL_VALUES);
SET @Report = JSON_MODIFY(@Report, 'append $', JSON_QUERY((
    SELECT N'03_FEATURE_COLUMNS' AS ReportSection, N'RESULTS_REQUIRE_REVIEW' AS QueryStatus,
        JSON_QUERY(@ResultsJson) AS ResultsJson FOR JSON PATH, WITHOUT_ARRAY_WRAPPER)));

-- Each query is isolated so a missing table/column does not hide later results.
DECLARE @CheckName nvarchar(128), @QuerySql nvarchar(max), @CheckStatus nvarchar(32);
DECLARE readiness_checks CURSOR LOCAL FAST_FORWARD FOR
SELECT CheckName, QuerySql FROM (VALUES
    (N'04_TASK_CATALOGS', N'
        SELECT regionCode, sourceSheet, sourceSha256, COUNT_BIG(*) AS CurrentActiveRows
        FROM pub.v1_TaskMaster
        GROUP BY regionCode, sourceSheet, sourceSha256 ORDER BY regionCode, sourceSheet;'),
    (N'05_DUPLICATE_TASKS_WITHIN_CATALOG', N'
        SELECT COUNT_BIG(*) AS DuplicateTaskCodeGroups FROM (
        SELECT regionCode, sourceSheet, taskCode
        FROM pub.v1_TaskMaster GROUP BY regionCode, sourceSheet, taskCode
        HAVING COUNT_BIG(*) > 1
        ) AS duplicates;'),
    (N'06_EU_ASSET_CATALOG', N'
        SELECT SourceFile, SourceSheet, SourceSha256, COUNT_BIG(*) AS AssetClassCount
        FROM ref.assetClassMaster GROUP BY SourceFile, SourceSheet, SourceSha256;'),
    (N'07_SEVEN_CATEGORIES', N'
        SELECT COALESCE(expected.CategoryCode, actual.CategoryCode) AS CategoryCode,
            actual.CategoryName, actual.EnabledForDemo,
            CASE WHEN expected.CategoryCode IS NULL THEN N''UNEXPECTED_CATEGORY''
                WHEN actual.CategoryCode IS NULL THEN N''MISSING_CATEGORY''
                WHEN actual.CategoryCode = N''CAPEX_POTENTIAL_BUNDLING''
                    AND actual.EnabledForDemo = 0 THEN N''DEFERRED_AS_EXPECTED''
                WHEN actual.EnabledForDemo = 0 THEN N''DISABLED_REVIEW_REQUIRED''
                ELSE N''ENABLED'' END AS CatalogStatus
        FROM (VALUES (N''CAPEX''), (N''NUVOLO_RM''), (N''OPEX_BELOW_THRESHOLD''),
            (N''OPEX_BY_NATURE''), (N''CAPEX_POTENTIAL_BUNDLING''),
            (N''CAPEX_MISSING_SITE''), (N''ARO_TAG'')) AS expected(CategoryCode)
        FULL OUTER JOIN ref.AssessmentOutcomeCategory AS actual
            ON actual.CategoryCode = expected.CategoryCode ORDER BY CategoryCode;'),
    (N'08_ACTIVE_THRESHOLDS', N'
        SELECT ThresholdID, ThresholdType, CountryRegion, Currency, GovernedThreshold,
            MinimumSiteAmount, ProjectBudgetMin, PolicyVersion, EffectiveFrom, EffectiveTo,
            CASE WHEN ThresholdType <> N''USD_BUDGET_EXPENDITURE'' OR Currency <> N''USD''
                    THEN N''NOT_USD_LINE_POLICY''
                WHEN EffectiveFrom IS NULL OR EffectiveFrom > @AsOfDate
                    OR (EffectiveTo IS NOT NULL AND EffectiveTo < @AsOfDate)
                    THEN N''NOT_EFFECTIVE_ON_REPORT_DATE''
                ELSE N''CHECK_REGION_AND_POLICY_APPROVAL'' END AS PolicyStatus
        FROM ref.CapitalizationThreshold WHERE IsActive = 1 ORDER BY ThresholdID;'),
    (N'09_EFFECTIVE_USD_POLICY_COUNT', N'
        SELECT COUNT_BIG(*) AS EffectiveUsdPolicyRows,
            N''Require an unambiguous applicable regional/global policy for each line.'' AS Interpretation
        FROM ref.CapitalizationThreshold WHERE IsActive = 1
            AND ThresholdType = N''USD_BUDGET_EXPENDITURE'' AND Currency = N''USD''
            AND EffectiveFrom <= @AsOfDate AND (EffectiveTo IS NULL OR EffectiveTo >= @AsOfDate);'),
    (N'10_ACTIVE_BUDGET_FX', N'
        SELECT BudgetExchangeRateID, SourceCurrency, TargetCurrency, UsdPerSourceUnit,
            CountryRegion, BudgetPeriod, RateVersion, SourceReference, EffectiveFrom, EffectiveTo,
            ApprovalStatus,
            CASE WHEN ApprovalStatus <> N''APPROVED'' OR ApprovedBy IS NULL OR ApprovedAtUtc IS NULL
                    THEN N''APPROVAL_INCOMPLETE''
                WHEN EffectiveFrom > @AsOfDate OR EffectiveTo < @AsOfDate
                    THEN N''NOT_EFFECTIVE_ON_REPORT_DATE''
                WHEN TargetCurrency <> N''USD'' OR UsdPerSourceUnit <= 0 THEN N''INVALID_USD_RATE''
                ELSE N''CHECK_CURRENCY_REGION_AND_UNIQUENESS'' END AS RateStatus
        FROM ref.BudgetExchangeRate WHERE IsActive = 1 ORDER BY SourceCurrency, CountryRegion;'),
    (N'11_REPAIR_MAINTENANCE_CATALOG', N'
        SELECT IndicatorID, Keyword, Category, SignalStrength, PolicyReference
        FROM ref.RepairMaintenanceIndicator ORDER BY IndicatorID;'),
    (N'12_ACTIVE_ARO_CATALOG', N'
        SELECT IndicatorID, Keyword, Category, RequiresRemovalContext, PolicyReference
        FROM ref.AROIndicator WHERE Active = 1 ORDER BY IndicatorID;'),
    (N'13_ACTIVE_NATURE_EXCLUSIONS', N'
        SELECT ExceptionID, ItemCategory, Keyword, PolicyReference, ApplicabilityRule
        FROM ref.NeverCapitalizeException WHERE Active = 1 ORDER BY ExceptionID;'),
    (N'14_POPA_AND_INPUT_COUNTS', N'
        SELECT ObjectName, [RowCount] FROM (
        SELECT N''prep.Site'' AS ObjectName, COUNT_BIG(*) AS [RowCount] FROM prep.Site
        UNION ALL SELECT N''prep.Project'', COUNT_BIG(*) FROM prep.Project
        UNION ALL SELECT N''prep.PurchaseOrder'', COUNT_BIG(*) FROM prep.PurchaseOrder
        UNION ALL SELECT N''prep.PurchaseOrderLine'', COUNT_BIG(*) FROM prep.PurchaseOrderLine
        UNION ALL SELECT N''prep.InvoicePackage'', COUNT_BIG(*) FROM prep.InvoicePackage
        UNION ALL SELECT N''prep.InvoiceLine'', COUNT_BIG(*) FROM prep.InvoiceLine
        ) AS counts;'),
    (N'15_PAUSED_POPA_SCHEMA_INFORMATION_ONLY', N'
        SELECT OBJECT_SCHEMA_NAME(object_id) + N''.'' + OBJECT_NAME(object_id) AS ObjectName,
            name AS ColumnName, is_nullable AS IsNullable
        FROM sys.columns
        WHERE (object_id = OBJECT_ID(N''prep.Project'')
            AND name IN (N''ProjectTotalBudget'', N''BundlingInScope''))
        OR (object_id = OBJECT_ID(N''prep.PurchaseOrderLine'')
            AND name IN (N''AFEProjectID'', N''SiteID'', N''POTaskCode'', N''VendorID''))
        ORDER BY ObjectName, ColumnName;'),
    (N'16_INVOICE_CURRENCY_REGION_COVERAGE', N'
        SELECT CountryRegion, Currency, COUNT_BIG(*) AS PackageRows
        FROM prep.InvoicePackage GROUP BY CountryRegion, Currency ORDER BY CountryRegion, Currency;'),
    (N'17_RECENT_RUN_HEADERS_NOT_NEW_RUN_VERIFICATION', N'
        SELECT TOP (5) WorkflowRunId, AssessmentCount, BundleGroupCount, BundleMemberCount, CreatedAtUtc
        FROM capex.AssessmentRun ORDER BY CreatedAtUtc DESC;'),
    (N'18_WORKER_PRINCIPAL', N'
        SELECT name, type_desc FROM sys.database_principals WHERE name = N''cict-ai-cus-capex-id'';'),
    (N'19_VISIBLE_WORKER_ROLES', N'
        SELECT member.name AS RuntimeIdentity, role.name AS RuntimeRole
        FROM sys.database_role_members AS membership
        JOIN sys.database_principals AS role ON role.principal_id = membership.role_principal_id
        JOIN sys.database_principals AS member ON member.principal_id = membership.member_principal_id
        WHERE member.name = N''cict-ai-cus-capex-id'';'),
    (N'20_VISIBLE_WORKER_AND_DIRECT_ROLE_PERMISSIONS', N'
        SELECT principal.name AS Grantee, permission.state_desc, permission.permission_name,
            permission.class_desc, OBJECT_SCHEMA_NAME(permission.major_id) AS ObjectSchema,
            OBJECT_NAME(permission.major_id) AS ObjectName,
            COL_NAME(permission.major_id, permission.minor_id) AS ColumnName
        FROM sys.database_permissions AS permission
        JOIN sys.database_principals AS principal ON principal.principal_id = permission.grantee_principal_id
        WHERE principal.name = N''cict-ai-cus-capex-id''
            OR principal.principal_id IN (
                SELECT membership.role_principal_id FROM sys.database_role_members AS membership
                JOIN sys.database_principals AS member ON member.principal_id = membership.member_principal_id
                WHERE member.name = N''cict-ai-cus-capex-id'')
        ORDER BY Grantee, ObjectSchema, ObjectName, permission.permission_name;')
) AS checks(CheckName, QuerySql);

OPEN readiness_checks;
FETCH NEXT FROM readiness_checks INTO @CheckName, @QuerySql;
WHILE @@FETCH_STATUS = 0
BEGIN
    SET @ResultsJson = NULL;
    SET @CheckStatus = N'RESULTS_REQUIRE_REVIEW';
    SET @QuerySql = RTRIM(@QuerySql);
    IF RIGHT(@QuerySql, 1) = N';'
        SET @QuerySql = LEFT(@QuerySql, LEN(@QuerySql) - 1);
    -- A scalar FOR JSON subquery can return NULL for an empty rowset.
    SET @QuerySql = N'SET @ResultsJson = COALESCE((' + @QuerySql
        + N' FOR JSON PATH, INCLUDE_NULL_VALUES), N''[]'');';
    BEGIN TRY
        EXEC sys.sp_executesql @QuerySql,
            N'@AsOfDate date, @ResultsJson nvarchar(max) OUTPUT',
            @AsOfDate = @PolicyAsOfDate, @ResultsJson = @ResultsJson OUTPUT;
        IF @ResultsJson IS NULL OR ISJSON(@ResultsJson) <> 1
            THROW 51621, 'Prerequisite query did not return valid JSON results.', 1;
    END TRY
    BEGIN CATCH
        SET @QueryErrors += 1;
        SET @CheckStatus = N'QUERY_ERROR';
        SET @ResultsJson = (SELECT @CheckName AS FailedCheck,
            ERROR_NUMBER() AS ErrorNumber, ERROR_MESSAGE() AS ErrorMessage
            FOR JSON PATH, INCLUDE_NULL_VALUES);
    END CATCH;
    SET @Report = JSON_MODIFY(@Report, 'append $', JSON_QUERY((
        SELECT @CheckName AS ReportSection, @CheckStatus AS QueryStatus,
            JSON_QUERY(@ResultsJson) AS ResultsJson FOR JSON PATH, WITHOUT_ARRAY_WRAPPER)));
    FETCH NEXT FROM readiness_checks INTO @CheckName, @QuerySql;
END;
CLOSE readiness_checks;
DEALLOCATE readiness_checks;

SET @ResultsJson = (SELECT @QueryErrors AS QueryErrorCount,
    N'Inspect every result, including empty catalogs, missing metadata and deferred features. Visible grants are not an effective-permission test of the worker identity.' AS Interpretation,
    N'Canada catalog selection and governed bundle formation remain paused. Do not apply migration 021 or load POPA as part of this check.' AS PausedScope
    FOR JSON PATH, INCLUDE_NULL_VALUES);
SET @Report = JSON_MODIFY(@Report, 'append $', JSON_QUERY((
    SELECT N'21_REPORT_COMPLETED_NOT_READINESS_APPROVAL' AS ReportSection,
        N'REPORT_ONLY_NOT_APPROVAL' AS QueryStatus, JSON_QUERY(@ResultsJson) AS ResultsJson
    FOR JSON PATH, WITHOUT_ARRAY_WRAPPER)));

SELECT report.ReportSection, report.QueryStatus,
    (SELECT COUNT_BIG(*) FROM OPENJSON(report.ResultsJson)) AS ResultRowCount,
    report.ResultsJson, @QueryErrors AS QueryErrorCount
FROM OPENJSON(@Report) AS item
CROSS APPLY OPENJSON(item.value) WITH (
    ReportSection nvarchar(128), QueryStatus nvarchar(32), ResultsJson nvarchar(max) AS JSON
) AS report
ORDER BY CONVERT(int, item.[key]);
