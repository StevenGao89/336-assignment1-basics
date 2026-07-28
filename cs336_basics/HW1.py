







def count_freq(pair: tuple,dist_table: dict):  # count freq of a pair token across words
    word_list = list(dist_table.keys())
    total = 0
    for word in word_list:
        if len(word) == 1:
            continue
        for i in range(len(word)-1):
            if word[i] == pair[0] and word[i+1] == pair[1]:
                total += dist_table[word]
    return total

def gen_token_pair_freq(dist_table: dict): # generate freq table for token pairs
    word_list = list(dist_table.keys())
    token_pair_freq = dict()
    pair_history = list()
    for word in word_list:
        if len(word) == 1:
            continue
        for i in range(0, len(word)-1):
            bytes_pair = word[i:i+2]
            if bytes_pair in pair_history:
                continue
            token_pair_freq[bytes_pair] = (token_pair_freq.get(bytes_pair,0) +
                                           count_freq(bytes_pair, dist_table))
            pair_history.append(bytes_pair)
    return token_pair_freq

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



def find_max_pair(dist_table: dict, token_pair_freq: dict):
    # this function find the most freq pair and output updated word_freq(dist_table)
    # and revised token_pair_freq
    # find the most freq pair
    max_pair = list(token_pair_freq.items())[0]
    for key,value in token_pair_freq.items():
        if value > max_pair[1]:
            max_pair = (key,value)
        if value == max_pair[1] and key > max_pair[0]:
            max_pair = (key, value)
    max_pair = max_pair[0]

    # revise word_freq_table using max_pair
    new_word_freq_table = bytes_merge(pair = max_pair, dist_table = dist_table)
    # revise token_pair_freq
    token1, token2 = max_pair
    token_pair_freq_copy = token_pair_freq.copy()
    token_pair_freq_copy.pop(max_pair)
    new_token_pair_freq = dict()
    for token_pair, freq in token_pair_freq_copy.items():
        if token_pair[1] == token1:
            new_token_pair = (token_pair[0], token1 + token2)
            new_freq = count_freq(pair = new_token_pair, dist_table = new_word_freq_table)
            new_token_pair_freq[new_token_pair] = new_freq
            if freq - new_freq > 0:
                new_token_pair_freq[token_pair] = freq - new_freq
            continue

        if token_pair[0] == token2:
            new_token_pair = (token1 + token2, token_pair[1])
            new_freq = count_freq(pair = new_token_pair, dist_table = new_word_freq_table)
            new_token_pair_freq[new_token_pair] = new_freq
            if freq-new_freq >0:
                new_token_pair_freq[token_pair] = freq - new_freq
            continue
        else:
            new_token_pair_freq[token_pair] = freq
    return max_pair, new_word_freq_table, new_token_pair_freq




# pre-tokenization

# BPE tokenizer
text = ("low low low low low\n"
             "lower lower widest widest widest\n"
             "newest newest newest newest newest newest")

txt_token = text.split()
freq_table = dict()
for word in txt_token:
    word_utf = word.encode("utf-8")
    word_utf_tup = tuple(bytes([b]) for b in word_utf)
    if word_utf_tup in freq_table:
        freq_table[word_utf_tup] += 1
    else:
        freq_table[word_utf_tup] = 1

token_pair_freq1 = gen_token_pair_freq(freq_table)
#a,b,c = find_max_pair(dist_table=freq_table, token_pair_freq=token_pair_freq1)


def bpe_tokenizer(token_pair_freq: dict,word_freq: dict ,vocab_size : int, special_token: list[str]):

    # initialize vocab
    vocab = dict() # collected merged token
    merge = list() # collected merging step, eg (b'a', b'st') -> a was merged with st
    vocab_len = 256 + len(special_token)
    for i in range(256):
        vocab[i] = bytes([i])
    for i in range(0, len(special_token)):
        vocab[256+i] = special_token[i].encode("utf-8")

    while vocab_len <= vocab_size:
        max_pair, new_word_freq_table, new_token_pair_freq = find_max_pair(dist_table=word_freq, token_pair_freq=token_pair_freq)
        word_freq = new_word_freq_table
        token_pair_freq = new_token_pair_freq
        vocab[vocab_len] = max_pair[0] + max_pair[1]
        merge.append(max_pair)
        vocab_len +=1
    return vocab,merge



txt_token = text.split()
freq_table = dict()
for word in txt_token:
    word_utf = word.encode("utf-8")
    word_utf_tup = tuple(bytes([b]) for b in word_utf)
    if word_utf_tup in freq_table:
        freq_table[word_utf_tup] += 1
    else:
        freq_table[word_utf_tup] = 1

token_pair_freq1 = gen_token_pair_freq(freq_table)
#a,b,c = find_max_pair(dist_table=freq_table, token_pair_freq=token_pair_freq1)
e,f = bpe_tokenizer(token_pair_freq=token_pair_freq1, word_freq=freq_table, vocab_size= 262, special_token=["endofstory"])












# def bpe_tokenize(text : str, special_tokens : list): #This is the main function
#
#     # initial vocabulary
#     init_voc = []
#     for b in range(0, 256):
#         init_voc.append(bytes([b]))
#     v1 = "<|endoftext|>"     ## add end of story
#     init_voc.append(v1.encode("utf8"))
#
#     # pre-tokenize
#     txt_token = text.split()
#     freq_table = dict()
#     for word in txt_token:
#         word_utf = word.encode("utf-8")
#         word_utf_tup = tuple(bytes([b]) for b in word_utf)
#         if word_utf_tup in freq_table:
#             freq_table[word_utf_tup] += 1
#         else:
#             freq_table[word_utf_tup] = 1
#
#     # six times of merging
#     for i in range(5):
#         pair_to_merge = find_max_pair(freq_table)
#         freq_table = bytes_merge(pair_to_merge, freq_table)
#
#     return(freq_table)









text = ("low low low low low\n"
             "lower lower widest widest widest\n"
             "newest newest newest newest newest newest")

txt_token = text.split()
freq_table = dict()
for word in txt_token:
    word_utf = word.encode("utf-8")
    word_utf_tup = tuple(bytes([b]) for b in word_utf)
    if word_utf_tup in freq_table:
        freq_table[word_utf_tup] += 1
    else:
        freq_table[word_utf_tup] = 1


token_pair_freq1 = gen_token_pair_freq(freq_table)
a,b,c = find_max_pair(dist_table=freq_table, token_pair_freq=token_pair_freq1)





# ## The following is helper code to chunk the corpus for parallelizing pre-tokenization
# import os
# from typing import BinaryIO
#
#
# def find_chunk_boundaries(
#         file: BinaryIO,
#         desired_num_chunks: int,
#         split_special_token: bytes,
# ) -> list[int]:
#     """
#     Chunk the file into parts that can be counted independently.
#     May return fewer chunks if the boundaries end up overlapping.
#     """
#     assert isinstance(split_special_token, bytes), "Must represent special token as a bytestring"
#
#     # Get total file size in bytes
#     file.seek(0, os.SEEK_END)
#     file_size = file.tell()
#     file.seek(0)
#
#     chunk_size = file_size // desired_num_chunks
#
#     # Initial guesses for chunk boundary locations, uniformly spaced
#     # Chunks start on previous index, don't include last index
#     chunk_boundaries = [i * chunk_size for i in range(desired_num_chunks + 1)]
#     chunk_boundaries[-1] = file_size
#
#     mini_chunk_size = 4096  # Read ahead by 4k bytes at a time
#
#     for bi in range(1, len(chunk_boundaries) - 1):
#         initial_position = chunk_boundaries[bi]
#         file.seek(initial_position)  # Start at boundary guess
#         while True:
#             mini_chunk = file.read(mini_chunk_size)  # Read a mini chunk
#
#             # If EOF, this boundary should be at the end of the file
#             if mini_chunk == b"":
#                 chunk_boundaries[bi] = file_size
#                 break
#
#             # Find the special token in the mini chunk
#             found_at = mini_chunk.find(split_special_token)
#             if found_at != -1:
#                 chunk_boundaries[bi] = initial_position + found_at
#                 break
#             initial_position += mini_chunk_size
#
#     # Make sure all boundaries are unique, but might be fewer than desired_num_chunks
#     return sorted(set(chunk_boundaries))

