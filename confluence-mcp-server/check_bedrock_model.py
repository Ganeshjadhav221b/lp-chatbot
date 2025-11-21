#!/usr/bin/env python3
"""
Check if Amazon Titan Embeddings V2 model is enabled in AWS Bedrock.
"""

import boto3
import sys
from botocore.exceptions import ClientError

def check_bedrock_model(model_id: str = "amazon.titan-embed-text-v2:0", region: str = "ap-south-1"):
    """
    Check if a Bedrock model is enabled in the AWS account.
    
    Args:
        model_id: The model ID to check
        region: AWS region to check
    """
    print(f"Checking Bedrock model access in region: {region}")
    print(f"Model ID: {model_id}")
    print("=" * 60)
    
    try:
        # Create Bedrock client
        bedrock = boto3.client('bedrock', region_name=region)
        
        # List all foundation models
        print("\nFetching available foundation models...")
        response = bedrock.list_foundation_models()
        
        models = response.get('modelSummaries', [])
        print(f"Found {len(models)} models available\n")
        
        # Check if our model is in the list
        model_found = False
        matching_models = []
        
        for model in models:
            model_id_full = model.get('modelId', '')
            if model_id in model_id_full or model_id_full in model_id:
                model_found = True
                matching_models.append(model)
        
        if model_found:
            print(f"✅ Model '{model_id}' IS ENABLED in your account!")
            print("\nModel details:")
            for model in matching_models:
                print(f"  - Model ID: {model.get('modelId')}")
                print(f"  - Model Name: {model.get('modelName', 'N/A')}")
                print(f"  - Provider: {model.get('providerName', 'N/A')}")
                print(f"  - Input Modalities: {model.get('inputModalities', [])}")
                print(f"  - Output Modalities: {model.get('outputModalities', [])}")
                print()
        else:
            print(f"❌ Model '{model_id}' is NOT ENABLED in your account")
            print("\nTo enable it:")
            print("1. Go to AWS Console → Bedrock → Model access")
            print(f"2. Select region: {region}")
            print("3. Click 'Manage model access'")
            print(f"4. Find and enable: {model_id}")
            print("5. Save changes")
            print("\nSimilar models found:")
            
            # Show similar Titan models
            titan_models = [m for m in models if 'titan' in m.get('modelId', '').lower()]
            if titan_models:
                for model in titan_models[:5]:  # Show first 5
                    print(f"  - {model.get('modelId')}")
            else:
                print("  (No Titan models found)")
        
        # Test if we can actually invoke the model
        if model_found:
            print("\n" + "=" * 60)
            print("Testing model invocation...")
            try:
                bedrock_runtime = boto3.client('bedrock-runtime', region_name=region)
                
                import json
                test_body = json.dumps({"inputText": "test"})
                
                response = bedrock_runtime.invoke_model(
                    modelId=model_id,
                    contentType="application/json",
                    accept="application/json",
                    body=test_body
                )
                
                result = json.loads(response['body'].read())
                embedding = result.get('embedding', [])
                
                if embedding:
                    print(f"✅ Model invocation successful!")
                    print(f"   Embedding dimension: {len(embedding)}")
                else:
                    print("⚠️  Model invocation returned no embedding")
                    
            except ClientError as e:
                error_code = e.response['Error']['Code']
                if error_code == 'AccessDeniedException':
                    print(f"❌ Access denied: Model '{model_id}' is listed but not accessible")
                    print("   You may need to enable model access in Bedrock console")
                else:
                    print(f"❌ Error invoking model: {error_code}")
                    print(f"   {e.response['Error']['Message']}")
            except Exception as e:
                print(f"❌ Error testing model: {e}")
        
        return model_found
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'AccessDeniedException':
            print(f"❌ Access denied to Bedrock API")
            print("   Check your AWS credentials and permissions")
        else:
            print(f"❌ AWS Error: {error_code}")
            print(f"   {e.response['Error']['Message']}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == "__main__":
    # Check the model used in the confluence server
    model_id = "amazon.titan-embed-text-v2:0"
    region = "ap-south-1"
    
    if len(sys.argv) > 1:
        model_id = sys.argv[1]
    if len(sys.argv) > 2:
        region = sys.argv[2]
    
    success = check_bedrock_model(model_id, region)
    
    sys.exit(0 if success else 1)



