
text = ("low low low low low\n"
             "lower lower widest widest widest\n"
             "newest newest newest newest newest newest")






def count_freq(pair: tuple,dist_table: dict):  # count freq of a pair token across words
    word_list = list(dist_table.keys())
    total = 0
    for word in word_list:
        if len(word) == 1:
            continue
        if any(word[i] == pair[0] and word[i+1] == pair[1]
               for i in range(len(word)-1)):
            total +=  dist_table[word]
    return total



def find_max_pair(dis_table : dict): # find the 'max' pair of tokens across words
    word_list = list(dis_table.keys())
    pair_dist_table = dict()
    pair_history = list()
    for word in word_list:
        if len(word) == 1:
            continue
        for i in range(0, len(word)-1):
            bytes_pair = word[i:i+2]
            if bytes_pair in pair_history:
                continue
            pair_dist_table[bytes_pair] = (pair_dist_table.get(bytes_pair,0) +
                                           count_freq(bytes_pair, dis_table))
            pair_history.append(bytes_pair)

    # find the pair with the most freq
    max_pair = list(pair_dist_table.items())[0]
    for key,value in pair_dist_table.items():
        if value > max_pair[1]:
            max_pair = (key,value)
        if value == max_pair[1] and key > max_pair[0]:
            max_pair = (key, value)
    return max_pair[0]

def bytes_merge_oneword (pair : tuple, word : tuple):  #merge bytes pair for on word
    token1, token2 = pair
    new_word = list()
    if len(word) == 1:
        return word
    i = 0
    while i < len(word):
        if i == len(word)-1:
            new_word.append(word[i])
            i +=1
        elif word[i] != token1:
            new_word.append(word[i])
            i += 1
        elif word[i+1] == token2:
            merged_token = token1 + token2
            new_word.append(merged_token)
            i += 2
        else:
            new_word.append(word[i])
            i += 1
    return tuple(new_word)



def bytes_merge (pair : tuple, dist_table : dict):
    new_dist_table = dict()
    for key, value in dist_table.items():
        new_key = bytes_merge_oneword(pair,key)
        new_dist_table[new_key] = dist_table[key]

    return new_dist_table







def bpe_tokenize(text : str, special_tokens : list): #This is the main function

    # initial vocabulary
    init_voc = []
    for b in range(0, 256):
        init_voc.append(bytes([b]))
    v1 = "<|endoftext|>"     ## add end of story
    init_voc.append(v1.encode("utf8"))

    # pre-tokenize
    txt_token = text.split()
    freq_table = dict()
    for word in txt_token:
        word_utf = word.encode("utf-8")
        word_utf_tup = tuple(bytes([b]) for b in word_utf)
        if word_utf_tup in freq_table:
            freq_table[word_utf_tup] += 1
        else:
            freq_table[word_utf_tup] = 1

    # six times of merging
    for i in range(5):
        pair_to_merge = find_max_pair(freq_table)
        freq_table = bytes_merge(pair_to_merge, freq_table)

    return(freq_table)









# text = ("low low low low low\n"
#              "lower lower widest widest widest\n"
#              "newest newest newest newest newest newest")
#
#
# print(bpe_tokenize(text, special_tokens=[]))





## The following is helper code to chunk the corpus for parallelizing pre-tokenization
import os
from typing import BinaryIO


def find_chunk_boundaries(
        file: BinaryIO,
        desired_num_chunks: int,
        split_special_token: bytes,
) -> list[int]:
    """
    Chunk the file into parts that can be counted independently.
    May return fewer chunks if the boundaries end up overlapping.
    """
    assert isinstance(split_special_token, bytes), "Must represent special token as a bytestring"

    # Get total file size in bytes
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)

    chunk_size = file_size // desired_num_chunks

    # Initial guesses for chunk boundary locations, uniformly spaced
    # Chunks start on previous index, don't include last index
    chunk_boundaries = [i * chunk_size for i in range(desired_num_chunks + 1)]
    chunk_boundaries[-1] = file_size

    mini_chunk_size = 4096  # Read ahead by 4k bytes at a time

    for bi in range(1, len(chunk_boundaries) - 1):
        initial_position = chunk_boundaries[bi]
        file.seek(initial_position)  # Start at boundary guess
        while True:
            mini_chunk = file.read(mini_chunk_size)  # Read a mini chunk

            # If EOF, this boundary should be at the end of the file
            if mini_chunk == b"":
                chunk_boundaries[bi] = file_size
                break

            # Find the special token in the mini chunk
            found_at = mini_chunk.find(split_special_token)
            if found_at != -1:
                chunk_boundaries[bi] = initial_position + found_at
                break
            initial_position += mini_chunk_size

    # Make sure all boundaries are unique, but might be fewer than desired_num_chunks
    return sorted(set(chunk_boundaries))

