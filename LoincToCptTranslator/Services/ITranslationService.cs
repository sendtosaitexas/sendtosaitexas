using LoincToCptTranslator.Models;

namespace LoincToCptTranslator.Services
{
    public interface ITranslationService
    {
        Task<TranslationResponse> TranslateLoincToCptAsync(TranslationRequest request);
        Task<LoincCode> GetLoincDetailsAsync(string loincCode);
        Task<CptCode> GetCptDetailsAsync(string cptCode);
        Task<List<TranslationMapping>> GetMappingsAsync(string loincCode);
    }
}