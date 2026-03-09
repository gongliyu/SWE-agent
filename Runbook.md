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

## Run inference

### gpt-5.3-codex
1. Run local proxy server
```shell
python local_oci_server.py
```
2. Keep the local proxy server running, then run SWE-agent with gpt-5.3-codex
```shell
./run_batch_openai.sh
```
3. Merge inference
```shell
sweagent merge-preds trajectories/eval_gpt_53
```

### Claude-sonnet-4.6
1. Run SWE-agent with claude-sonnet-4.6, it will take a few hours
```shell
./run_batch_claude_sonnet.sh
```
2. Merge inference
```shell
sweagent merge-preds trajectories/eval_claude_sonnet_4_6
```

### Claude-opus-4.6
1. Run SWE-agent with claude-opus-4.6, it will take a few hours
```shell
./run_batch_claude_opus.sh
```
2. Merge inference
```shell
sweagent merge-preds trajectories/eval_claude_opus_4_6
```