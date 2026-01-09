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

class Checker:
    def __init__(self):
        self.cfg = GRAMMAR
        self.lexer = Lexer()
        self.parser = LL1_Parser(GRAMMAR)
        
        self.error = False
        self.msg = ""
        
    def run(self, input:str):
        
        def split_sentences():
            lines = []
            sentence = ''
            for char in input:
                sentence = sentence + char
                if char in '.!?': 
                    lines.append(sentence)
                    sentence = ''

            for i,line in enumerate(lines): 
                if line[0].isspace(): lines[i] = line[1:]
            
            return lines
        
        # Compile
        def check_sentence(line):
            
            print(f'Sentence: {line}')
            
            tokens = self.lexer.scan(line)
            # print(f'Tokens: {[x.token_type() for x in tokens]}\n')
            
            execution = self.parser.parse(tokens, True)
            if isinstance(execution, tuple):
                var, data, index = execution
                self.error = True
                self.msg = f"Grammatical mistake detected: Unexpected token '{data}' at index {index}."
            else:
                self.msg = 'All good! The sentence is grammatically correct.'
            
            print()
        
        lines = split_sentences()
        for l in lines:
            check_sentence(l)
            if self.error:
                print(f"❌ {self.msg}\n")
            else:
                print(f"✅ {self.msg}\n")
            
        self.error = False