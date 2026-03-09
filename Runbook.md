# Prepare environment
## (For Mac only) Install OrbStack
1. Install with homebrew 
```shell
brew install orbstack 
```
2. Start OrbStack
    1. Start applications (launchpad), open OrbStack 
    2. Click “Docker”
3. Verify installation 
```shell
docker context ls 
```

## Create conda env
```shell
conda create -n SWE-agent python=3.11 -y
conda activate SWE-agent
pip install --upgrade pip setuptools wheel
```

## Clone and install SWE-agent
```shell
git clone https://github.com/gongliyu/SWE-agent.git
cd SWE-agent
pip install -e .
```

## Configure api-key
Create a file with similar content as follows
```ini
# GitHub Token (去 github.com -> Settings -> Developer settings -> Personal access tokens 生成一个 Classic Token，不需要勾选特殊权限，默认即可)
GITHUB_TOKEN="ghp_xxxxxxxxxx"

# Anthropic API Key (测试 Claude 4.6 用)
ANTHROPIC_API_KEY="sk-ant-apixxxxxx"

# OpenAI API Key (测试 GPT-5.3-codex 用)
OPENAI_API_KEY="sk-proj-你的OpenAI密钥"

# Google Gemini API Key (测试 Gemini 3.1 用)
GEMINI_API_KEY="AIzaSy_你的Gemini密钥"
```

# Run inference

## gpt-5.3-codex
1. Run local proxy server
```shell
python local_oci_server.py
```
2. Keep the local proxy server running, then run SWE-agent with gpt-5.3-codex
```shell
./run_batch_openai.sh
```

## Claude-sonnet-4.6
```shell
./run_batch_claude.sh claude-sonnet-4-6
```

## Claude-opus-4.6
```shell
./run_batch_claude_opus.sh claude-opus-4-6
```
