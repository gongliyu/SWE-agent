from argparse import ArgumentParser
from oci_openai import OciOpenAI, OciSessionAuth

def chat(prompt,
           api_type="chat",
           config_profile='DEFAULT',
           endpoint=None,
           compartment_id=None,
           seed=None,
           max_tokens=None,
           max_completion_tokens=None,
           temperature=None,
           model_id='openai.gpt-4o'):
    endpoint = endpoint or 'https://ppe.inference.generativeai.us-chicago-1.oci.oraclecloud.com'
    endpoint += '/20231130/actions/v1'
    endpoint = 'https://ppe.inference.generativeai.us-chicago-1.oci.oraclecloud.com/v1'
    compartment_id = compartment_id or 'ocid1.tenancy.oc1..aaaaaaaantce3zzeco5k4bk63mr5hnn5rxnlsstvo3snm2twdzk2lw6vcgyq'

    client = OciOpenAI(
        base_url=endpoint,
        auth=OciSessionAuth(profile_name=config_profile),
        compartment_id=compartment_id,
    )
    if api_type.lower() == 'chat':
        completion = client.chat.completions.create(
            model=model_id,
            temperature=temperature,
            max_tokens=max_tokens,
            max_completion_tokens=max_completion_tokens,
            seed=seed,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                },
            ],

        )
        return completion.choices[0].message.content
    elif api_type.lower() == 'responses':
        responses = client.responses.create(
            model=model_id,
            input=prompt,
            # tools=[{
            #     "type": "web_search"
            # }]
        )
        print(responses.output)
        return responses.output_text
    else:
        raise ValueError('api type must be "chat" or "responses"')

if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('--prompt', default='Tell me a joke.')
    parser.add_argument('--api-type', default='responses')
    parser.add_argument('--endpoint', type=str, default=None)
    parser.add_argument('--compartment-id', type=str, default=None)
    parser.add_argument('--model-id', type=str, default='openai.gpt-5.2-codex')
    clargs = parser.parse_args()
    print(openai(**vars(clargs)))