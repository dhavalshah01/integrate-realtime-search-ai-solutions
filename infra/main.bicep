// ============================================================================
// Main Deployment: Real-Time Search in AI Solutions
// ============================================================================
// Deploys:
//   1. AI Services Account with GPT-4.1 model
//   2. Foundry Project (for Agent Service — Lab 3)
//   3. Bing Grounding resource with project connection
// ============================================================================

targetScope = 'resourceGroup'

@description('Base name for the AI Services account')
param aiServicesName string = 'aiServices'

@description('Azure region for deployment')
param location string = 'eastus'

@description('OpenAI model to deploy')
param modelName string = 'gpt-4.1'

@description('Model format')
param modelFormat string = 'OpenAI'

@description('Model version')
param modelVersion string = '2025-04-14'

@description('Model SKU name')
param modelSkuName string = 'GlobalStandard'

@description('Model deployment capacity (TPM in thousands)')
param modelCapacity int = 30

@description('Foundry Project name')
param projectName string = 'realtime-search-project'

@description('Foundry Project display name')
param projectDisplayName string = 'Real-Time Search Project'

@description('Foundry Project description')
param projectDescription string = 'Workshop project for real-time search demos'

// Generate a unique suffix for resource names
param deploymentTimestamp string = utcNow('yyyyMMddHHmmss')
var uniqueSuffix = substring(uniqueString('${resourceGroup().id}-${deploymentTimestamp}'), 0, 4)
var accountName = toLower('${aiServicesName}${uniqueSuffix}')

// ============================================================================
// Step 1: AI Services Account + Model Deployment
// ============================================================================
module aiAccount 'modules/ai-account.bicep' = {
  name: 'deploy-ai-account-${uniqueSuffix}'
  params: {
    account_name: accountName
    location: location
    modelName: modelName
    modelFormat: modelFormat
    modelVersion: modelVersion
    modelSkuName: modelSkuName
    modelCapacity: modelCapacity
  }
}

// ============================================================================
// Step 2: Foundry Project (needed for Agent Service in Lab 3)
// ============================================================================
module aiProject 'modules/ai-project.bicep' = {
  name: 'deploy-project-${uniqueSuffix}'
  params: {
    account_name: aiAccount.outputs.account_name
    location: location
    project_name: projectName
    description: projectDescription
    display_name: projectDisplayName
  }
}

// ============================================================================
// Step 3: Bing Grounding Resource + Project Connection
// ============================================================================
module bingGrounding 'modules/bing-grounding.bicep' = {
  name: 'deploy-bing-${uniqueSuffix}'
  params: {
    account_name: aiAccount.outputs.account_name
    project_name: aiProject.outputs.project_name
  }
}

// ============================================================================
// Outputs — used to configure the demo applications
// ============================================================================
output AZURE_OPENAI_ENDPOINT string = 'https://${aiAccount.outputs.account_name}.openai.azure.com/'
output AI_SERVICES_ACCOUNT_NAME string = aiAccount.outputs.account_name
output MODEL_DEPLOYMENT_NAME string = modelName
output BING_RESOURCE_NAME string = bingGrounding.outputs.bingResourceName
output BING_CONNECTION_NAME string = bingGrounding.outputs.bingConnectionName
output PROJECT_ENDPOINT string = 'https://${aiAccount.outputs.account_name}.services.ai.azure.com/api/projects/${aiProject.outputs.project_name}'
output RESOURCE_GROUP string = resourceGroup().name
