from compiler import *

# Define variables and terminals
VARIABLES = ['S', 'NP', 'NP\'', 'VP', 'VP1', 'VP2', 'PP', 'CN', 'CV', 'CV\'', 'JP', 'JP\'', 'AP', 'AP\'']
TERMINALS = ['det', 'adjv', 'advb', 'noun', 'verb', 'prep', 'prop', 'pron', 'punc']  # adj=adjective, noun=noun, verb=verb, prep=preposition

# Initialize CFG
GRAMMAR = CFG(VARIABLES, TERMINALS)
GRAMMAR.parseRulesFromFile('cfg.txt')

# Initialize Compiler Frontend (Lexer and Parser)
LEXER = Lexer()
PARSER = LL1_Parser(GRAMMAR)

# Compile
def check_sentence(sentence:str):
    
    print(f'Input: {sentence}')
    
    tokens = LEXER.scan(sentence)
    print(f'Tokens: {[x.token_type() for x in tokens]}\n')
    
    if PARSER.parse(tokens, True):
        print("This sentence is valid!")
    else: print('Invalid sentence!')
    
    print()