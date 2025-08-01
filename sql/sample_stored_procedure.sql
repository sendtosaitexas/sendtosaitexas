-- Sample stored procedure for LOINC to CPT code translation
-- This is a template - adjust based on your actual database schema

CREATE OR ALTER PROCEDURE sp_TranslateLOINCToCPT
    @LOINCCode NVARCHAR(50)
AS
BEGIN
    SET NOCOUNT ON;
    
    DECLARE @CPTCode NVARCHAR(10)
    DECLARE @Description NVARCHAR(255)
    DECLARE @MappingConfidence DECIMAL(3,2)
    
    -- Sample query - replace with your actual table structure
    SELECT TOP 1 
        @CPTCode = cpt.CPT_Code,
        @Description = cpt.Description,
        @MappingConfidence = mapping.Confidence_Score
    FROM LOINCToCPTMapping mapping
    INNER JOIN CPTCodes cpt ON mapping.CPT_Code = cpt.CPT_Code
    WHERE mapping.LOINC_Code = @LOINCCode
    AND mapping.IsActive = 1
    ORDER BY mapping.Confidence_Score DESC;
    
    -- Return the result
    SELECT 
        @CPTCode AS CPT_Code,
        @Description AS Description,
        @MappingConfidence AS Mapping_Confidence;
END

-- Sample table structure for reference:
/*
CREATE TABLE LOINCCodes (
    LOINC_Code NVARCHAR(50) PRIMARY KEY,
    Display_Name NVARCHAR(255),
    Component NVARCHAR(255),
    Property NVARCHAR(100),
    Time_Aspect NVARCHAR(50),
    System NVARCHAR(100),
    Scale_Type NVARCHAR(50),
    Method_Type NVARCHAR(100)
);

CREATE TABLE CPTCodes (
    CPT_Code NVARCHAR(10) PRIMARY KEY,
    Description NVARCHAR(255),
    Category NVARCHAR(100),
    IsActive BIT DEFAULT 1
);

CREATE TABLE LOINCToCPTMapping (
    MappingID INT IDENTITY(1,1) PRIMARY KEY,
    LOINC_Code NVARCHAR(50) REFERENCES LOINCCodes(LOINC_Code),
    CPT_Code NVARCHAR(10) REFERENCES CPTCodes(CPT_Code),
    Confidence_Score DECIMAL(3,2),
    Mapping_Source NVARCHAR(100),
    IsActive BIT DEFAULT 1,
    CreatedDate DATETIME2 DEFAULT GETDATE(),
    UpdatedDate DATETIME2 DEFAULT GETDATE()
);
*/