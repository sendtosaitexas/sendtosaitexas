using LoincToCptTranslator.Models;

namespace LoincToCptTranslator.Data
{
    public class InMemoryDataRepository : IDataRepository
    {
        private readonly List<LoincCode> _loincCodes;
        private readonly List<CptCode> _cptCodes;
        private readonly List<TranslationMapping> _mappings;

        public InMemoryDataRepository()
        {
            _loincCodes = InitializeLoincCodes();
            _cptCodes = InitializeCptCodes();
            _mappings = InitializeMappings();
        }

        public async Task<LoincCode> GetLoincCodeAsync(string code)
        {
            return await Task.FromResult(_loincCodes.FirstOrDefault(l => l.Code == code));
        }

        public async Task<CptCode> GetCptCodeAsync(string code)
        {
            return await Task.FromResult(_cptCodes.FirstOrDefault(c => c.Code == code));
        }

        public async Task<List<TranslationMapping>> GetMappingsAsync(string loincCode)
        {
            return await Task.FromResult(_mappings.Where(m => m.LoincCode == loincCode && m.IsActive).ToList());
        }

        public async Task<List<LoincCode>> GetAllLoincCodesAsync()
        {
            return await Task.FromResult(_loincCodes);
        }

        public async Task<List<CptCode>> GetAllCptCodesAsync()
        {
            return await Task.FromResult(_cptCodes);
        }

        private List<LoincCode> InitializeLoincCodes()
        {
            return new List<LoincCode>
            {
                new LoincCode
                {
                    Code = "718-7",
                    LongName = "Hemoglobin [Mass/volume] in Blood",
                    ShortName = "Hemoglobin",
                    Component = "Hemoglobin",
                    Property = "MCnc",
                    TimeAspect = "Pt",
                    System = "Bld",
                    ScaleType = "Qn",
                    MethodType = "",
                    Status = "ACTIVE"
                },
                new LoincCode
                {
                    Code = "4544-3",
                    LongName = "Hematocrit [Volume Fraction] of Blood by Automated count",
                    ShortName = "Hematocrit",
                    Component = "Hematocrit",
                    Property = "VFr",
                    TimeAspect = "Pt",
                    System = "Bld",
                    ScaleType = "Qn",
                    MethodType = "Automated count",
                    Status = "ACTIVE"
                },
                new LoincCode
                {
                    Code = "2093-3",
                    LongName = "Cholesterol [Mass/volume] in Serum or Plasma",
                    ShortName = "Cholesterol",
                    Component = "Cholesterol",
                    Property = "MCnc",
                    TimeAspect = "Pt",
                    System = "Ser/Plas",
                    ScaleType = "Qn",
                    MethodType = "",
                    Status = "ACTIVE"
                },
                new LoincCode
                {
                    Code = "33747-0",
                    LongName = "Anesthesia physical status modifier",
                    ShortName = "Anesthesia physical status",
                    Component = "Anesthesia physical status",
                    Property = "Type",
                    TimeAspect = "Pt",
                    System = "^Patient",
                    ScaleType = "Nom",
                    MethodType = "",
                    Status = "ACTIVE"
                }
            };
        }

        private List<CptCode> InitializeCptCodes()
        {
            return new List<CptCode>
            {
                new CptCode
                {
                    Code = "85027",
                    Description = "Blood count; complete (CBC), automated (Hgb, Hct, RBC, WBC and platelet count) and automated differential WBC count",
                    Category = "Pathology and Laboratory",
                    Section = "Hematology and Coagulation Procedures",
                    SubSection = "Blood Count",
                    RVU = 0.23m,
                    Status = "Active",
                    EffectiveDate = new DateTime(2021, 1, 1),
                    ExpirationDate = null
                },
                new CptCode
                {
                    Code = "85025",
                    Description = "Blood count; complete (CBC), automated (Hgb, Hct, RBC, WBC and platelet count)",
                    Category = "Pathology and Laboratory",
                    Section = "Hematology and Coagulation Procedures",
                    SubSection = "Blood Count",
                    RVU = 0.17m,
                    Status = "Active",
                    EffectiveDate = new DateTime(2021, 1, 1),
                    ExpirationDate = null
                },
                new CptCode
                {
                    Code = "80061",
                    Description = "Lipid panel",
                    Category = "Pathology and Laboratory",
                    Section = "Chemistry Procedures",
                    SubSection = "Lipid Panel",
                    RVU = 0.44m,
                    Status = "Active",
                    EffectiveDate = new DateTime(2021, 1, 1),
                    ExpirationDate = null
                },
                new CptCode
                {
                    Code = "83718",
                    Description = "Lipoprotein, direct measurement; high density cholesterol (HDL cholesterol)",
                    Category = "Pathology and Laboratory",
                    Section = "Chemistry Procedures",
                    SubSection = "Lipoproteins",
                    RVU = 0.17m,
                    Status = "Active",
                    EffectiveDate = new DateTime(2021, 1, 1),
                    ExpirationDate = null
                },
                new CptCode
                {
                    Code = "00100",
                    Description = "Anesthesia for procedures on salivary glands, including biopsy",
                    Category = "Anesthesia",
                    Section = "Anesthesia for Procedures on the Head",
                    SubSection = "Salivary Glands",
                    RVU = 3.0m,
                    Status = "Active",
                    EffectiveDate = new DateTime(2021, 1, 1),
                    ExpirationDate = null
                }
            };
        }

        private List<TranslationMapping> InitializeMappings()
        {
            return new List<TranslationMapping>
            {
                new TranslationMapping
                {
                    LoincCode = "718-7",
                    CptCode = "85027",
                    MappingType = "Direct",
                    ConfidenceScore = 0.95,
                    Notes = "Hemoglobin is included in complete blood count",
                    Source = "LOINC-CPT Mapping Database",
                    CreatedDate = DateTime.UtcNow.AddDays(-30),
                    LastUpdated = DateTime.UtcNow.AddDays(-5),
                    IsActive = true
                },
                new TranslationMapping
                {
                    LoincCode = "718-7",
                    CptCode = "85025",
                    MappingType = "Direct",
                    ConfidenceScore = 0.90,
                    Notes = "Hemoglobin is included in complete blood count without differential",
                    Source = "LOINC-CPT Mapping Database",
                    CreatedDate = DateTime.UtcNow.AddDays(-30),
                    LastUpdated = DateTime.UtcNow.AddDays(-5),
                    IsActive = true
                },
                new TranslationMapping
                {
                    LoincCode = "4544-3",
                    CptCode = "85027",
                    MappingType = "Direct",
                    ConfidenceScore = 0.95,
                    Notes = "Hematocrit is included in complete blood count",
                    Source = "LOINC-CPT Mapping Database",
                    CreatedDate = DateTime.UtcNow.AddDays(-30),
                    LastUpdated = DateTime.UtcNow.AddDays(-5),
                    IsActive = true
                },
                new TranslationMapping
                {
                    LoincCode = "4544-3",
                    CptCode = "85025",
                    MappingType = "Direct",
                    ConfidenceScore = 0.90,
                    Notes = "Hematocrit is included in complete blood count without differential",
                    Source = "LOINC-CPT Mapping Database",
                    CreatedDate = DateTime.UtcNow.AddDays(-30),
                    LastUpdated = DateTime.UtcNow.AddDays(-5),
                    IsActive = true
                },
                new TranslationMapping
                {
                    LoincCode = "2093-3",
                    CptCode = "80061",
                    MappingType = "Direct",
                    ConfidenceScore = 0.85,
                    Notes = "Cholesterol is included in lipid panel",
                    Source = "LOINC-CPT Mapping Database",
                    CreatedDate = DateTime.UtcNow.AddDays(-30),
                    LastUpdated = DateTime.UtcNow.AddDays(-5),
                    IsActive = true
                },
                new TranslationMapping
                {
                    LoincCode = "2093-3",
                    CptCode = "83718",
                    MappingType = "Approximate",
                    ConfidenceScore = 0.70,
                    Notes = "Cholesterol measurement, but HDL specific",
                    Source = "LOINC-CPT Mapping Database",
                    CreatedDate = DateTime.UtcNow.AddDays(-30),
                    LastUpdated = DateTime.UtcNow.AddDays(-5),
                    IsActive = true
                },
                new TranslationMapping
                {
                    LoincCode = "33747-0",
                    CptCode = "00100",
                    MappingType = "Conditional",
                    ConfidenceScore = 0.60,
                    Notes = "Anesthesia physical status - contextual mapping to anesthesia procedures",
                    Source = "LOINC-CPT Mapping Database",
                    CreatedDate = DateTime.UtcNow.AddDays(-30),
                    LastUpdated = DateTime.UtcNow.AddDays(-5),
                    IsActive = true
                }
            };
        }
    }
}