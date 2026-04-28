// ============================================================================
// Bing Grounding Resource + Project Connection
// ============================================================================
// Deploys:
//   1. Bing Grounding resource for direct API and MCP access
//   2. Bing Connection in the Foundry Project (for Agent Service — Lab 3)
// ============================================================================

param account_name string
param project_name string
param bingSearchName string = 'bingsearch-${account_name}'

#disable-next-line BCP081
resource bingSearch 'Microsoft.Bing/accounts@2020-06-10' = {
  name: bingSearchName
  location: 'global'
  sku: {
    name: 'G1'
  }
  kind: 'Bing.Grounding'
}

// Reference the existing AI Services account and project
#disable-next-line BCP081
resource aiServicesAccount 'Microsoft.CognitiveServices/accounts@2025-04-01-preview' existing = {
  name: account_name
}

#disable-next-line BCP081
resource project 'Microsoft.CognitiveServices/accounts/projects@2025-04-01-preview' existing = {
  parent: aiServicesAccount
  name: project_name
}

// Create a Bing Grounding connection in the Foundry Project
#disable-next-line BCP081
resource bingConnection 'Microsoft.CognitiveServices/accounts/projects/connections@2025-04-01-preview' = {
  parent: project
  name: 'bing-grounding'
  properties: {
    category: 'BingGrounding'
    target: bingSearch.id
    authType: 'ApiKey'
    credentials: {
      key: bingSearch.listKeys().key1
    }
  }
}

output bingResourceName string = bingSearch.name
output bingResourceId string = bingSearch.id
output bingConnectionName string = bingConnection.name
