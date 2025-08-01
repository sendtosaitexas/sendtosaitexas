using LoincToCptTranslator.Models;
using LoincToCptTranslator.Data;
using Microsoft.Extensions.Logging;

namespace LoincToCptTranslator.Services
{
    public class TranslationService : ITranslationService
    {
        private readonly IDataRepository _dataRepository;
        private readonly ILogger<TranslationService> _logger;

        public TranslationService(IDataRepository dataRepository, ILogger<TranslationService> logger)
        {
            _dataRepository = dataRepository;
            _logger = logger;
        }

        public async Task<TranslationResponse> TranslateLoincToCptAsync(TranslationRequest request)
        {
            try
            {
                _logger.LogInformation($"Starting translation for LOINC code: {request.LoincCode}");

                var response = new TranslationResponse
                {
                    LoincCode = request.LoincCode,
                    Success = true
                };

                // Get LOINC details if requested
                if (request.IncludeDetails)
                {
                    response.LoincDetails = await GetLoincDetailsAsync(request.LoincCode);
                }

                // Get mappings
                var mappings = await GetMappingsAsync(request.LoincCode);
                
                if (!mappings.Any())
                {
                    response.Success = false;
                    response.ErrorMessage = $"No CPT mappings found for LOINC code: {request.LoincCode}";
                    _logger.LogWarning(response.ErrorMessage);
                    return response;
                }

                // Filter by confidence score
                var filteredMappings = mappings.Where(m => m.ConfidenceScore >= request.MinConfidenceScore).ToList();

                if (!filteredMappings.Any())
                {
                    response.Success = false;
                    response.ErrorMessage = $"No CPT mappings found for LOINC code: {request.LoincCode} with minimum confidence score of {request.MinConfidenceScore}";
                    _logger.LogWarning(response.ErrorMessage);
                    return response;
                }

                // Sort by confidence score (highest first)
                filteredMappings = filteredMappings.OrderByDescending(m => m.ConfidenceScore).ToList();

                // Convert to translation results
                foreach (var mapping in filteredMappings)
                {
                    var result = new TranslationResult
                    {
                        CptCode = mapping.CptCode,
                        MappingType = mapping.MappingType,
                        ConfidenceScore = mapping.ConfidenceScore,
                        Notes = mapping.Notes
                    };

                    // Get CPT details if requested
                    if (request.IncludeDetails)
                    {
                        result.CptDetails = await GetCptDetailsAsync(mapping.CptCode);
                    }

                    response.Results.Add(result);

                    // If not including alternatives, only return the best match
                    if (!request.IncludeAlternatives)
                    {
                        break;
                    }
                }

                _logger.LogInformation($"Translation completed successfully. Found {response.Results.Count} result(s)");
                return response;
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, $"Error translating LOINC code: {request.LoincCode}");
                return new TranslationResponse
                {
                    LoincCode = request.LoincCode,
                    Success = false,
                    ErrorMessage = "An error occurred during translation"
                };
            }
        }

        public async Task<LoincCode> GetLoincDetailsAsync(string loincCode)
        {
            return await _dataRepository.GetLoincCodeAsync(loincCode);
        }

        public async Task<CptCode> GetCptDetailsAsync(string cptCode)
        {
            return await _dataRepository.GetCptCodeAsync(cptCode);
        }

        public async Task<List<TranslationMapping>> GetMappingsAsync(string loincCode)
        {
            return await _dataRepository.GetMappingsAsync(loincCode);
        }
    }
}