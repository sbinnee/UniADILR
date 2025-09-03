import json
import re
import sys
import random

import nltk
from nltk.tokenize import sent_tokenize

nltk.download('punkt_tab')


def fix_jsonl_file(input_file, output_file):
    """
    Fix JSONL file by removing hypothesis from context and adjusting sentence numbers.

    Args:
        input_file (str): Path to input JSONL file
        output_file (str): Path to output JSONL file
    """

    with open(input_file, 'r', encoding='utf-8') as infile, \
         open(output_file, 'w', encoding='utf-8') as outfile:

        for line_num, line in enumerate(infile, 1):
            try:
                data = json.loads(line.strip())
                print(f"Processing line {line_num}")
                fixed_data = fix_single_entry(data, line_num)
                outfile.write(json.dumps(fixed_data) + '\n')

            except json.JSONDecodeError as e:
                print(f"Error parsing JSON on line {line_num}: {e}")
                continue
            except Exception as e:
                print(f"Error processing line {line_num}: {e}")
                continue

def fix_single_entry(data, line_num=None):
    """
    Fix a single JSON entry by removing hypothesis from context and adjusting numbers.

    Either remove or update.

    Args:
        data (dict): Single JSON entry

    Returns:
        dict: Fixed JSON entry
    """
    if 'context' not in data or 'hypothesis' not in data:
        return data

    context = data['context']
    hypothesis = data['hypothesis']

    # Find which sentence matches the hypothesis
    sentence_to_remove = None
    for sent_key, sent_text in context.items():
        if sent_text.strip() == hypothesis.strip():
            sentence_to_remove = sent_key
            break

    if sentence_to_remove is None:
        print("No matching sentence found for hypothesis")
        return data

    # Extract the number from the sentence key (e.g., "sent3" -> 3)
    removed_sent_num = int(re.search(r'(\d+)', sentence_to_remove).group(1))

    # Create new context without the matching sentence
    new_context = {}
    if len(_sents := sent_tokenize(data['hypothesis'])) == 2 and line_num != 494:
        # Replace
        ctx, hyp = _sents
        print(f"Fix: '{ctx}' & '{hyp}'")
        for sent_key, sent_text in context.items():
            if sent_key == f'sent{removed_sent_num}':
                new_context[sent_key] = ctx
            else:
                new_context[sent_key] = sent_text
        # Update the data with new context
        data['context'] = new_context
        # update hypothesis
        data['hypothesis'] = hyp
        # update proof
        data['proof'] = f'sent{removed_sent_num} & ' + data['proof']
    else:
        # Remove
        print(f"Remove {sentence_to_remove} (matched hypothesis)")
        for sent_key, sent_text in context.items():
            sent_num = int(re.search(r'(\d+)', sent_key).group(1))
            if sent_num == removed_sent_num:
                # Skip the sentence that matches hypothesis
                continue
            elif sent_num > removed_sent_num:
                # Shift down by 1
                new_sent_num = sent_num - 1
                new_context[f"sent{new_sent_num}"] = sent_text
            else:
                # Keep the same number
                new_context[sent_key] = sent_text
        # Update the data with new context
        data['context'] = new_context
        # Update proof if it exists
        if 'proof' in data:
            data['proof'] = update_proof_references(data['proof'], removed_sent_num)


    # Take out premise and insert it in context
    # For some cases (10/510), a premise was wrongly placed with the hypothesis.
    # It turned out they always have 2 sentences in hypothesis, where the first
    # one should have been another context, and the second one is the only
    # hypothesis.
    # def update_context(ind, ctx):
    #     new_context = {}
    #     for sent_key, sent_text in context.items():
    #         sent_num = int(re.search(r'(\d+)', sent_key).group(1))
    #         if sent_num >= ind:
    #             new_context[f"sent{sent_num}"] = sent_text
    #         else:
    #             new_context[sent_key] = sent_text

    #     # finally, update the new context
    #     new_context[f"sent{ind}"] = ctx
    #     data['context'] = new_context


    # if len(_sents := sent_tokenize(data['hypothesis'])) == 2:
    #     ctx, hyp = _sents
    #     if seed:
    #         rand = random.Random(seed)
    #         ind = rand.randrange(1, len(data['context']) + 1 + 1)
    #     else:
    #         ind = random.randrange(1, len(data['context']) + 1 + 1)
    #     print(f"Insert `{ctx}` as 'sent{ind}' ")
    #     update_context(ind, ctx)
    #     print(f"Update proof accordingly")
    #     update_proof(ind)
    #     # update hypothesis
    #     data['hypothesis'] = hyp

    return data

def update_proof_references(proof, removed_sent_num):
    """
    Update sentence references in proof after removing a sentence.

    Args:
        proof (str): Original proof string
        removed_sent_num (int): Number of the removed sentence

    Returns:
        str: Updated proof string
    """

    def replace_sent_ref(match):
        sent_num = int(match.group(1))
        if sent_num > removed_sent_num:
            return f"sent{sent_num - 1}"
        else:
            return match.group(0)

    # Replace all "sentX" references where X > removed_sent_num
    updated_proof = re.sub(r'sent(\d+)', replace_sent_ref, proof)

    return updated_proof

def process_single_json_string(json_string):
    """
    Process a single JSON string (useful for testing).

    Args:
        json_string (str): JSON string to process

    Returns:
        str: Fixed JSON string
    """

    data = json.loads(json_string)
    fixed_data = fix_single_entry(data)
    return json.dumps(fixed_data, indent=2)

# Example usage
if __name__ == "__main__":
    # For processing a file:
    # fix_jsonl_file('input.jsonl', 'output.jsonl')

    # For testing with your example:
    example_json = """{
        "context": {
            "sent1": "\\"The Tenure of Kings and Magistrates\\" immediately influenced the political works and theories of many others, including Bulstrode Whitelocke, John Canne, John Lilburne, John Twyn, and various anonymous works",
            "sent2": "She was also a descendant of John Alden and Priscilla Alden, who sailed to America on the \\"Mayflower\\", and a cousin of John and John Quincy Adams",
            "sent3": "John is someone who exercises regularly. John likely has better cardiovascular health.",
            "sent4": "Another circumstance is that someone has braille in an electronic braille notetaker that they want to produce in inkprint to be shared with someone who does not read braille.",
            "sent5": "Some companies and organizations do not view someone who fulfills an obligation within a grace period any differently from someone who does so before the original deadline",
            "sent6": "The John Fitzgerald Kennedy National Historic Site is the birthplace and childhood home of John F",
            "sent7": "Traders John Petty and Henry Smith had a trading post at Shamokin as early as 1728, as did Samuel Cozzens, John Hart, John Fisher, Timothy Higgins, Jonah Davenport, Alexander and Jack Armstrong, Woodworth Arnold, James Smith, John Scull and his brother Nicholas Scull II, and Anthony Sadowski",
            "sent8": "The fundraising arm of St John of God Health Care is the St John of God Foundation, established in 1994 by the Sisters of St John of God",
            "sent9": "It would seem that Roberts, although possibly an alias for a John Gilbert, is not the same John Gilbert",
            "sent10": "John Burton Cleland was born in Norwood, South Australia a grandson of John Fullerton Cleland and son of Dr William Lennox Cleland (1847–1918) and Matilda Lauder Cleland née Burton (1848–1928) a daughter of John Hill Burton FRSE",
            "sent11": "People who exercise regularly tend to have better cardiovascular health",
            "sent12": "Kroenen, who originally played the part of a meek character, who Del Toro describes as someone who is likely to say \\"Aargh! Don't break the machine!\\" is here portrayed as a murderous soldier who is inhumanly loyal to Rasputin"
        },
        "hypothesis": "John is someone who exercises regularly. John likely has better cardiovascular health.",
        "proof": "sent11 -> hypothesis",
        "reasoning_type": "deduction"
    }"""

    print("Original:")
    print(example_json)
    print("\nFixed:")
    print(process_single_json_string(example_json))

    fix_jsonl_file(sys.argv[1], sys.argv[2])
