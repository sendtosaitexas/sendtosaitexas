using System;
using System.IO;
using System.Threading.Tasks;
using Microsoft.AspNetCore.Mvc;
using Microsoft.Azure.WebJobs;
using Microsoft.Azure.WebJobs.Extensions.Http;
using Microsoft.AspNetCore.Http;
using Microsoft.Extensions.Logging;
using Newtonsoft.Json;
using LoincToCptTranslator.Services;
using LoincToCptTranslator.Models;
using System.ComponentModel.DataAnnotations;

namespace LoincToCptTranslator
{
    public class LoincToCptFunction
    {
        private readonly ITranslationService _translationService;

        public LoincToCptFunction(ITranslationService translationService)
        {
            _translationService = translationService;
        }

        [FunctionName("TranslateLoinctoCpt")]
        public async Task<IActionResult> TranslateLoincToCpt(
            [HttpTrigger(AuthorizationLevel.Function, "get", "post", Route = "translate")] HttpRequest req,
            ILogger log)
        {
            try
            {
                log.LogInformation("LOINC to CPT translation request received.");

                TranslationRequest request;

                if (req.Method == "GET")
                {
                    // Handle GET request with query parameters
                    var loincCode = req.Query["loincCode"].ToString();
                    if (string.IsNullOrEmpty(loincCode))
                    {
                        return new BadRequestObjectResult(new { error = "loincCode parameter is required" });
                    }

                    request = new TranslationRequest
                    {
                        LoincCode = loincCode,
                        IncludeDetails = bool.TryParse(req.Query["includeDetails"], out bool includeDetails) && includeDetails,
                        IncludeAlternatives = bool.TryParse(req.Query["includeAlternatives"], out bool includeAlternatives) && includeAlternatives,
                        MinConfidenceScore = double.TryParse(req.Query["minConfidenceScore"], out double minScore) ? minScore : 0.5
                    };
                }
                else
                {
                    // Handle POST request with JSON body
                    string requestBody = await new StreamReader(req.Body).ReadToEndAsync();
                    if (string.IsNullOrEmpty(requestBody))
                    {
                        return new BadRequestObjectResult(new { error = "Request body is required for POST requests" });
                    }

                    try
                    {
                        request = JsonConvert.DeserializeObject<TranslationRequest>(requestBody);
                    }
                    catch (JsonException ex)
                    {
                        log.LogError(ex, "Invalid JSON in request body");
                        return new BadRequestObjectResult(new { error = "Invalid JSON format in request body" });
                    }
                }

                // Validate the request
                var validationResults = new List<ValidationResult>();
                var validationContext = new ValidationContext(request);
                if (!Validator.TryValidateObject(request, validationContext, validationResults, true))
                {
                    var errors = validationResults.Select(vr => vr.ErrorMessage).ToArray();
                    return new BadRequestObjectResult(new { error = "Validation failed", details = errors });
                }

                // Perform the translation
                var response = await _translationService.TranslateLoincToCptAsync(request);

                if (response.Success)
                {
                    return new OkObjectResult(response);
                }
                else
                {
                    return new NotFoundObjectResult(response);
                }
            }
            catch (Exception ex)
            {
                log.LogError(ex, "Unexpected error during LOINC to CPT translation");
                return new StatusCodeResult(500);
            }
        }

        [FunctionName("GetLoincDetails")]
        public async Task<IActionResult> GetLoincDetails(
            [HttpTrigger(AuthorizationLevel.Function, "get", Route = "loinc/{code}")] HttpRequest req,
            string code,
            ILogger log)
        {
            try
            {
                log.LogInformation($"LOINC details request for code: {code}");

                if (string.IsNullOrEmpty(code))
                {
                    return new BadRequestObjectResult(new { error = "LOINC code is required" });
                }

                var loincDetails = await _translationService.GetLoincDetailsAsync(code);

                if (loincDetails == null)
                {
                    return new NotFoundObjectResult(new { error = $"LOINC code '{code}' not found" });
                }

                return new OkObjectResult(loincDetails);
            }
            catch (Exception ex)
            {
                log.LogError(ex, $"Error retrieving LOINC details for code: {code}");
                return new StatusCodeResult(500);
            }
        }

        [FunctionName("GetCptDetails")]
        public async Task<IActionResult> GetCptDetails(
            [HttpTrigger(AuthorizationLevel.Function, "get", Route = "cpt/{code}")] HttpRequest req,
            string code,
            ILogger log)
        {
            try
            {
                log.LogInformation($"CPT details request for code: {code}");

                if (string.IsNullOrEmpty(code))
                {
                    return new BadRequestObjectResult(new { error = "CPT code is required" });
                }

                var cptDetails = await _translationService.GetCptDetailsAsync(code);

                if (cptDetails == null)
                {
                    return new NotFoundObjectResult(new { error = $"CPT code '{code}' not found" });
                }

                return new OkObjectResult(cptDetails);
            }
            catch (Exception ex)
            {
                log.LogError(ex, $"Error retrieving CPT details for code: {code}");
                return new StatusCodeResult(500);
            }
        }

        [FunctionName("HealthCheck")]
        public Task<IActionResult> HealthCheck(
            [HttpTrigger(AuthorizationLevel.Anonymous, "get", Route = "health")] HttpRequest req,
            ILogger log)
        {
            log.LogInformation("Health check requested");
            
            return Task.FromResult<IActionResult>(new OkObjectResult(new 
            { 
                status = "healthy", 
                timestamp = DateTime.UtcNow,
                version = "1.0.0",
                service = "LOINC to CPT Translator"
            }));
        }
    }
}
