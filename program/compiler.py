import spacy
from pathlib import Path
from itertools import groupby

class CFG:
    def __init__(self, vars:list[str], terms:list[str]):
        self.__variables:list[str] = vars
        self.__terminals:list[str] = terms
        
        self.start_var:str = vars[0]
        self.__check_start()
        
        self.__rules:dict[str, list[str]] = {}
        self.__initialize_cfg()
        
        self.EPSILON:str = 'ε'
        
    def __str__(self):
        string = ''
        for rhs, lhs in self.__rules.items():
            for p in lhs: string += f"{rhs} -> {p}\n"
        return string
        
    def __check_start(self):
        if len(self.__variables) < 1: raise ValueError("Variables not defined")
        
    def __initialize_cfg(self):
        for var in self.__variables: self.__rules[var] = list()
        
    def getGrammar(self):
        return self.__rules
    
    def parseProds(self, var:str):
        return [r.split(" ") for r in self.__rules[var]]
    
    def getVars(self):
        return self.__variables
    
    def getTerms(self):
        return self.__terminals
        
    def addRule(self, var:str, prod:str):
        if var not in self.__variables: 
            raise ValueError("Variable not defined!")
        elif not all(p in self.__variables or p in self.__terminals for p in prod.split(' ')): 
            raise ValueError("Undefined element in production!")
        elif prod not in self.__rules[var]: 
            self.__rules[var].append(prod)
            
    def setRules(self, var:str, prods:list[str]):
        if var not in self.__variables: 
            raise ValueError("Variable not defined!")
        elif not all(all(p in self.__variables or p in self.__terminals for p in prod.split(' ')) for prod in prods): 
            raise ValueError("Undefined element in production!")
        else:
            self.__rules[var] = prods
            
    def parseRulesFromFile(self, filepath:str):
        
        # Parse CFG file
        path = Path(__file__).resolve().parent / filepath
        with open(path) as file:
            
            E_CODE = 'Îµ'
            
            rules = [line.strip() for line in file if line.strip()]
            
            for r in rules:
                components = r.split(" ")
                arrow = components.index('->')
                
                # Catch Non-terminal
                var = components[0]
                
                # Catach production rules
                rhs = components[arrow+1:]
                rhs = [list(group) for k, group in groupby(rhs, key=lambda x: x == '|') if not k]

                prod = [" ".join(i) for i in rhs]
                
                for p in prod:
                    if p == E_CODE: self.addEpsilonRule(var)
                    else: self.addRule(var, p)
        
    def addEpsilonRule(self, var:str):
        if var not in self.__variables: 
            raise ValueError("Variable not defined!")
        elif self.EPSILON not in self.__rules[var]: 
            self.__rules[var].append(self.EPSILON)
            
    def hasEpsilon(self, var:str):
        if var not in self.__variables: 
            raise ValueError("Variable not defined!")
        elif self.EPSILON in self.__rules[var]: 
            return True
        else:
            return False
            
class Token:
    def __init__(self, type:str, data:str, index:str):
        self.__type = type
        self.__data = data
        self.__index = index
        
    def __repr__(self):
        return f'Token({self.__type}, "{self.__data}", {self.__index})'
        
    def token_type(self):
        return self.__type
    
    def data(self):
        return self.__data
    
    def index(self):
        return self.__index
            
class Lexer:
    def __init__(self):
        self.__NLP = spacy.load("en_core_web_sm")

    def scan(self, line:str, token_class:str='pos') -> list[Token]:
        scan_result = self.__NLP(line)
        
        token_convert = {
            'DET'   : 'det',
            'AUX'   : 'aux',
            'NOUN'  : 'noun',
            'PRON'  : 'pron',
            'PROPN' : 'prop',
            'VERB'  : 'verb',
            'ADP'   : 'prep',
            'ADJ'   : 'adjv',
            'ADV'   : 'advb',
            'CCONJ' : 'conj',
            'PUNCT' : 'punc'
        }
        
        tokens = []
        for x in scan_result:
            if token_class.lower() == 'pos': t_class = x.pos_
            elif token_class.lower() == 'tag': t_class = x.tag_
            else: raise ValueError("invalid token class, either 'pos' or 'tag'")
            
            if t_class in token_convert.keys(): t_class = token_convert[t_class]
            
            token = Token(t_class, x.text, x.idx)
            tokens.append(token)
        
        return tokens
        
class LL1_Parser:
    
    def __init__(self, cfg:CFG):
        self.cfg = cfg
        self.start_symbol = self.cfg.start_var
        
        self.__follow_cache = {}
        self.__first_sets = {}
        self.__parse_table = dict[str, dict[str, str]]
        self.__table_init()
    
    def __precompute_follows(self) -> dict:
        
        # Initialize all FOLLOW sets
        follow_sets = {var: set() for var in self.cfg.getVars()}
        
        # Rule 1: Start symbol gets $
        follow_sets[self.start_symbol].add('$')
        
        # Precompute FIRST sets for quick access
        first_sets = {}
        for var in self.cfg.getVars():
            first_sets[var] = self.FIRST(var)
        
        changed = True
        while changed:
            changed = False
            
            for lhs_var in self.cfg.getVars():
                for production in self.cfg.parseProds(lhs_var):
                    
                    # Process each position in production
                    for i in range(len(production)):
                        B = production[i]
                        if B not in self.cfg.getVars():
                            continue  # Only variables have FOLLOW sets
                        
                        # Check if B is followed by something
                        if i + 1 < len(production):
                            beta = production[i+1:]
                            
                            # Compute FIRST(β)
                            first_beta = self.FIRST(beta)
                            
                            # Add FIRST(β) - {ε} to FOLLOW(B)
                            for term in first_beta:
                                if term != self.cfg.EPSILON:
                                    if term not in follow_sets[B]:
                                        follow_sets[B].add(term)
                                        changed = True
                            
                            # If ε ∈ FIRST(β), add FOLLOW(A) to FOLLOW(B)
                            if self.cfg.EPSILON in first_beta:
                                for term in follow_sets[lhs_var]:
                                    if term not in follow_sets[B]:
                                        follow_sets[B].add(term)
                                        changed = True
                        
                        # B is at the end
                        else:
                            # Add FOLLOW(A) to FOLLOW(B)
                            for term in follow_sets[lhs_var]:
                                if term not in follow_sets[B]:
                                    follow_sets[B].add(term)
                                    changed = True
        
        # Store for individual access
        self.__follow_cache = follow_sets
        return follow_sets
    
    def __table_init(self):
        
        def check_conflicts():
            """Check for conflicts in the parse table."""
            conflicts = []
            for nonterm in self.__parse_table:
                for term in self.__parse_table[nonterm]:
                    if self.__parse_table[nonterm][term] is not None:
                        # Check if it's a list (multiple entries)
                        if isinstance(self.__parse_table[nonterm][term], list):
                            conflicts.append((nonterm, term, self.__parse_table[nonterm][term]))
            
            if conflicts:
                print(f"Warning: Found {len(conflicts)} parse table conflicts")
                for nonterm, term, prods in conflicts:
                    print(f"  [{nonterm}, {term}]: {prods}")
                    
        # Raw table assignment
        def add_to_table(var:str, term:str, production:str):
        
            if term == self.cfg.EPSILON: return  # Don't add epsilon as column
            
            # Handle '$' as end marker
            if term == '$': term = '$'
            
            # Check if cell is already occupied
            if self.__parse_table[var][term] is not None:
                if self.__parse_table[var][term] != production:
                    # Only raise error if it's a different production
                    if production != self.cfg.EPSILON or self.__parse_table[var][term] != '':
                        '''
                        raise ValueError(
                            f"LL(1) Conflict at [{var}, {term}]: "
                            f"'{self.__parse_table[var][term]}' vs '{production}'"
                        )
                        '''
                        print(
                            f"WARNING: Conflict at [{var}, {term}]: "
                            f"'{self.__parse_table[var][term]}' vs '{production}'"
                        )
            
            # Add production to table (use empty string for ε)
            if production == self.cfg.EPSILON: self.__parse_table[var][term] = ''
            else: self.__parse_table[var][term] = production
        
        # Assignment with preferences to adjust to english grammar
        def add_to_table2(var:str, term:str, production:str):
            """
            Add production to parse table with conflict resolution.
            For NPprime, prefer PP over ε when both match.
            """
            if term == self.cfg.EPSILON:
                return
            
            if self.__parse_table[var][term] is not None:
                # CONFLICT RESOLUTION RULES:
                current = self.__parse_table[var][term]
                
                # # Rule 1: For NPprime with prep, ALWAYS choose PP over ε
                # if var == 'NP\'' and term == 'prep':
                #     if production == 'PP':  # Always choose PP
                #         self.__parse_table[var][term] = production
                #     # If production is ε, ignore it (keep PP)
                #     return
                
                # Rule 2: For VPprime with prep, ALWAYS choose PP over ε  
                if var == 'VP2' and term == 'prep':
                    if production == 'PP':  # Always choose PP
                        self.__parse_table[var][term] = production
                    return
                
                # For VP1 conflicts:
                if var == 'VP1':
                    # Rule 1: For advb, prefer AP VP2 (adverb first)
                    if term == 'advb':
                        if 'AP' in production and 'VP2' in production:
                            self.__parse_table[var][term] = production  # Choose AP VP2
                        return
                    
                    # Rule 2: For prep, prefer VP2 AP (PP first, then maybe adverb)
                    if term == 'prep':
                        if 'VP2' in production and 'AP' in production:
                            self.__parse_table[var][term] = production  # Choose VP2 AP
                        elif 'VP2' in production:
                            self.__parse_table[var][term] = production  # Choose VP2
                        return
                
                # Rule 3: General rule - prefer non-epsilon over epsilon
                if production == self.cfg.EPSILON and current != self.cfg.EPSILON:
                    return  # Keep non-epsilon
                elif current == self.cfg.EPSILON and production != self.cfg.EPSILON:
                    self.__parse_table[var][term] = production  # Replace epsilon
                    return
                else:
                    # Real conflict (both non-epsilon)
                    raise ValueError(f"Unresolvable conflict at [{var}, {term}]")
            else:
                # No conflict
                self.__parse_table[var][term] = production
        
        # Initialize empty table: non-terminals × (terminals + $)
        terminals = self.cfg.getTerms() + ['$']
        self.__parse_table = {var: {term: None for term in terminals} for var in self.cfg.getVars()}
        
        # Compute FIRST and FOLLOW sets if not already computed
        if not hasattr(self, '__first_sets'):
            self.__first_sets = {}
            for var in self.cfg.getVars():
                self.__first_sets[var] = self.FIRST(var)
        
        if not hasattr(self, '__follow_cache'):
            self.__precompute_follows()
        
        # Process each production in the grammar
        for A in self.cfg.getVars():  # A is the non-terminal
            for production in self.cfg.parseProds(A):
                # production is a list of symbols
                
                # Compute FIRST(α) for this production
                first_alpha = self.FIRST(production)
                
                # Rule 1: For each terminal in FIRST(α)
                for terminal in first_alpha:
                    if terminal != self.cfg.EPSILON:
                        # Add production to table[A, terminal]
                        prod_str = " ".join(production)
                        add_to_table2(A, terminal, prod_str)
                
                # Rule 2: If ε ∈ FIRST(α)
                if self.cfg.EPSILON in first_alpha:
                    # For each terminal in FOLLOW(A)
                    for terminal in self.FOLLOW(A):
                        # terminal could be '$' or regular terminal
                        prod_str = " ".join(production)
                        add_to_table2(A, terminal, prod_str)
        
        # Check for conflicts (more than one production in a cell)
        check_conflicts()
    
    def FIRST(self, data:str|list) -> set:
        res = set()
        
        if isinstance(data, list): seq = [data]
        elif isinstance(data, str) and data in self.cfg.getVars(): seq = self.cfg.parseProds(data)
        else: raise ValueError("Invalid input")
        
        for production in seq:
            
            if production == self.cfg.EPSILON:
                res.add(self.cfg.EPSILON)
                continue
                
            # Process each character in the production until we find a non-epsilon generating variable
            all_epsilon_so_far = True
            
            for char in production:
                if char in self.cfg.getVars():
                    first_of_var = self.FIRST(char)
                    
                    # Add all terminals from this variable (except epsilon)
                    for terminal in first_of_var:
                        if terminal != self.cfg.EPSILON:
                            res.add(terminal)
                    
                    # If this variable can't derive epsilon, stop processing
                    if not self.cfg.hasEpsilon(char):
                        all_epsilon_so_far = False
                        break
                else:
                    # Terminal character
                    res.add(char)
                    all_epsilon_so_far = False
                    break
            
            # If all characters in production can derive epsilon, add epsilon to FIRST
            if all_epsilon_so_far:
                res.add(self.cfg.EPSILON)
                
        return res

    def FOLLOW(self, var: str) -> set:
        if not hasattr(self, '__follow_cache'):
            self.__precompute_follows()
        return self.__follow_cache.get(var, set())
    
    def displayTable(self):
        """Print the parse table in a readable format."""
        
        print("\n" + "="*60)
        print("LL(1) PARSE TABLE")
        print("="*60)
        
        # Get all terminals (including $)
        terminals = self.cfg.getTerms() + ['$']
        
        # Print header
        header = f"{'NT/T':<15}" + "".join([f"{t:<15}" for t in terminals])
        print(header)
        print("-"*len(header))
        
        # Print each row
        for nonterm in self.cfg.getVars():
            row = f"{nonterm:<15}"
            for term in terminals:
                entry = self.__parse_table[nonterm][term]
                if entry is None:
                    row += f"{'':<15}"
                elif entry == "":
                    row += f"{'ε':<15}"
                else:
                    # Truncate if too long
                    display = entry if len(entry) < 12 else entry[:9] + "..."
                    row += f"{display:<15}"
            print(row)
    
    def getParse(self, nonterminal:str, lookahead:str) -> list:
        data = self.__parse_table[nonterminal][lookahead]
        if data is not None:
            return self.__parse_table[nonterminal][lookahead].split(" ")
        else:
            return None
    
    def parse(self, tokens:list[Token], _debug:bool = False):
        
        # tokens = [x.token_type() for x in tokens]
        
        token_index = 0
        tokens.append(Token('$', '$', -1))  # End marker
        stack = ['$', self.start_symbol]
        
        character_index = 0
        error = None
        
        while stack and token_index < len(tokens) and (error is None):
            if _debug: print(f"Stack = {stack}\t")
            
            top = stack.pop()
            lookahead = tokens[token_index]
            
            if _debug: print(f"Index: {token_index} | Top = {top} | lookahead = {lookahead}")
            
            if top in self.cfg.getTerms() or top == self.cfg.EPSILON or top == '$':
                if top == self.cfg.EPSILON:
                    if _debug: print('Epsilon!\n')
                    continue
                    
                elif top == lookahead.token_type() or top == lookahead.data(): 
                    if _debug: print('Match!\n')
                    token_index += 1
                
                else:
                    error = (top, lookahead.data(), lookahead.index())
                
            elif top in self.cfg.getVars():
                push = self.getParse(top, lookahead.token_type())
                
                if _debug: print(f"parse: {push}\n")
                
                if push is not None:
                    if push == self.cfg.EPSILON: continue
                    else:
                        push = push[::-1]
                        for s in push: stack.append(s)
                        
                else:
                    error = (top, lookahead.data(), lookahead.index())
                
            else:
                error = (top, lookahead.data(), lookahead.index())
                
        if error: return error
        else: return True
        