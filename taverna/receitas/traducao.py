"""Tradução dos ingredientes que vêm das APIs (inglês -> português).
O que não estiver aqui fica em inglês, e o Miguel corrige ao editar."""

INGREDIENTES = {
    # ---- destilados e licores ----
    "rum": "rum", "light rum": "rum branco", "white rum": "rum branco", "dark rum": "rum escuro",
    "gold rum": "rum dourado", "spiced rum": "rum com especiarias", "añejo rum": "rum envelhecido",
    "151 proof rum": "rum 151", "coconut rum": "rum de coco", "malibu rum": "rum de coco (Malibu)",
    "gin": "gin", "dry gin": "gin seco", "sloe gin": "sloe gin", "vodka": "vodka", "lemon vodka": "vodka de limão",
    "vanilla vodka": "vodka de baunilha", "tequila": "tequila", "mezcal": "mezcal", "cachaca": "cachaça",
    "cachaça": "cachaça", "pisco": "pisco", "brandy": "conhaque", "cognac": "conhaque", "apricot brandy": "licor de damasco",
    "cherry brandy": "licor de cereja", "apple brandy": "brandy de maçã", "whiskey": "uísque", "whisky": "uísque",
    "bourbon": "bourbon", "scotch": "uísque escocês", "rye whiskey": "uísque de centeio", "irish whiskey": "uísque irlandês",
    "blended whiskey": "uísque", "triple sec": "triple sec", "cointreau": "Cointreau", "grand marnier": "Grand Marnier",
    "blue curacao": "curaçau blue", "kahlua": "licor de café (Kahlúa)", "coffee liqueur": "licor de café",
    "baileys irish cream": "Baileys", "irish cream": "creme irlandês (Baileys)", "amaretto": "amaretto",
    "peach schnapps": "licor de pêssego", "creme de cacao": "licor de cacau", "creme de menthe": "licor de menta",
    "creme de cassis": "licor de cassis", "midori melon liqueur": "licor de melão (Midori)", "absinthe": "absinto",
    "sambuca": "sambuca", "galliano": "Galliano", "drambuie": "Drambuie", "chambord raspberry liqueur": "licor de framboesa",
    "maraschino liqueur": "licor maraschino", "elderflower cordial": "xarope de sabugueiro", "st. germain": "licor de sabugueiro",
    "benedictine": "Bénédictine", "green chartreuse": "Chartreuse verde", "yellow chartreuse": "Chartreuse amarelo",
    "southern comfort": "Southern Comfort", "jägermeister": "Jägermeister", "jagermeister": "Jägermeister",
    "sweet vermouth": "vermute tinto", "dry vermouth": "vermute seco", "vermouth": "vermute", "campari": "Campari",
    "aperol": "Aperol", "lillet blanc": "Lillet blanc", "sherry": "xerez", "port": "vinho do Porto",
    # ---- vinhos, cervejas, refrigerantes ----
    "champagne": "champanhe", "prosecco": "prosecco", "sparkling wine": "espumante", "red wine": "vinho tinto",
    "white wine": "vinho branco", "dry white wine": "vinho branco seco", "beer": "cerveja", "lager": "cerveja lager",
    "cider": "sidra", "apple cider": "sidra de maçã", "soda water": "água com gás", "club soda": "água com gás",
    "carbonated water": "água com gás", "tonic water": "água tônica", "ginger ale": "ginger ale", "ginger beer": "cerveja de gengibre",
    "coca-cola": "Coca-Cola", "cola": "refrigerante de cola", "sprite": "refrigerante de limão", "7-up": "refrigerante de limão",
    "lemon-lime soda": "refrigerante de limão", "lemonade": "limonada", "red bull": "energético", "energy drink": "energético",
    "water": "água", "hot water": "água quente", "cold water": "água gelada", "ice": "gelo", "crushed ice": "gelo picado",
    "coffee": "café", "espresso": "café espresso", "tea": "chá", "hot chocolate": "chocolate quente",
    # ---- frutas e sucos ----
    "lime": "limão", "lime juice": "suco de limão", "lime peel": "casca de limão", "lemon": "limão-siciliano",
    "lemon juice": "suco de limão-siciliano", "lemon peel": "casca de limão-siciliano", "orange": "laranja",
    "orange juice": "suco de laranja", "orange peel": "casca de laranja", "pineapple": "abacaxi", "pineapple juice": "suco de abacaxi",
    "cranberry juice": "suco de cranberry", "grapefruit juice": "suco de toranja", "apple juice": "suco de maçã",
    "tomato juice": "suco de tomate", "passion fruit": "maracujá", "passion fruit juice": "suco de maracujá",
    "strawberries": "morangos", "strawberry": "morango", "raspberries": "framboesas", "blueberries": "mirtilos",
    "blackberries": "amoras", "banana": "banana", "bananas": "bananas", "mango": "manga", "watermelon": "melancia",
    "melon": "melão", "peach": "pêssego", "apple": "maçã", "apples": "maçãs", "pear": "pera", "grapes": "uvas",
    "cherry": "cereja", "cherries": "cerejas", "maraschino cherry": "cereja em calda", "kiwi": "kiwi",
    "coconut": "coco", "avocado": "abacate", "raisins": "uvas-passas", "olive": "azeitona", "olives": "azeitonas",
    # ---- açúcares e xaropes ----
    "sugar": "açúcar", "sugar syrup": "xarope de açúcar", "simple syrup": "xarope de açúcar", "powdered sugar": "açúcar de confeiteiro",
    "icing sugar": "açúcar de confeiteiro", "caster sugar": "açúcar refinado", "brown sugar": "açúcar mascavo",
    "dark brown sugar": "açúcar mascavo", "granulated sugar": "açúcar", "honey": "mel", "agave syrup": "xarope de agave",
    "maple syrup": "xarope de bordo", "grenadine": "groselha", "orgeat syrup": "xarope de amêndoas", "falernum": "falernum",
    "sweet and sour": "mix agridoce", "sour mix": "mix agridoce", "chocolate syrup": "calda de chocolate",
    # ---- bitters e temperos de drink ----
    "angostura bitters": "Angostura", "bitters": "bitter", "orange bitters": "bitter de laranja", "peychaud bitters": "bitter Peychaud",
    "tabasco sauce": "molho Tabasco", "worcestershire sauce": "molho inglês", "celery salt": "sal de aipo",
    # ---- laticínios e ovos ----
    "egg": "ovo", "eggs": "ovos", "egg white": "clara de ovo", "egg whites": "claras de ovo", "egg yolk": "gema de ovo",
    "egg yolks": "gemas de ovo", "milk": "leite", "whole milk": "leite integral", "cream": "creme de leite",
    "heavy cream": "creme de leite fresco", "double cream": "creme de leite fresco", "single cream": "creme de leite",
    "light cream": "creme de leite", "half-and-half": "creme de leite leve", "whipped cream": "chantilly", "sour cream": "creme azedo",
    "creme fraiche": "creme fraîche", "yogurt": "iogurte", "greek yogurt": "iogurte grego", "natural yoghurt": "iogurte natural",
    "butter": "manteiga", "unsalted butter": "manteiga sem sal", "cheese": "queijo", "cheddar cheese": "queijo cheddar",
    "parmesan": "parmesão", "parmesan cheese": "parmesão", "parmigiano-reggiano": "parmesão", "mozzarella": "muçarela",
    "feta": "queijo feta", "cream cheese": "cream cheese", "ricotta": "ricota", "condensed milk": "leite condensado",
    "coconut milk": "leite de coco", "coconut cream": "creme de coco", "cream of coconut": "creme de coco",
    "vanilla ice-cream": "sorvete de creme", "ice cream": "sorvete",
    # ---- carnes e peixes ----
    "chicken": "frango", "chicken breast": "peito de frango", "chicken breasts": "peitos de frango", "chicken thighs": "sobrecoxas de frango",
    "chicken legs": "coxas de frango", "beef": "carne bovina", "minced beef": "carne moída", "ground beef": "carne moída",
    "beef brisket": "peito bovino", "steak": "bife", "pork": "carne de porco", "pork chops": "costeletas de porco",
    "bacon": "bacon", "ham": "presunto", "sausages": "linguiças", "sausage": "linguiça", "chorizo": "chouriço",
    "lamb": "cordeiro", "lamb mince": "carne moída de cordeiro", "turkey": "peru", "duck": "pato", "fish": "peixe",
    "salmon": "salmão", "tuna": "atum", "cod": "bacalhau", "white fish": "peixe branco", "prawns": "camarões",
    "king prawns": "camarões grandes", "shrimp": "camarão", "mussels": "mexilhões", "squid": "lula",
    # ---- verduras, legumes e grãos ----
    "garlic": "alho", "garlic clove": "dente de alho", "onion": "cebola", "onions": "cebolas", "red onion": "cebola roxa",
    "red onions": "cebolas roxas", "spring onions": "cebolinha", "shallots": "chalotas", "leek": "alho-poró",
    "tomato": "tomate", "tomatoes": "tomates", "chopped tomatoes": "tomate pelado picado", "cherry tomatoes": "tomates-cereja",
    "tomato puree": "purê de tomate", "tomato paste": "extrato de tomate", "passata": "passata de tomate",
    "potato": "batata", "potatoes": "batatas", "sweet potato": "batata-doce", "carrot": "cenoura", "carrots": "cenouras",
    "celery": "salsão", "mushrooms": "cogumelos", "spinach": "espinafre", "peas": "ervilhas", "sweetcorn": "milho",
    "corn": "milho", "red pepper": "pimentão vermelho", "green pepper": "pimentão verde", "yellow pepper": "pimentão amarelo",
    "bell pepper": "pimentão", "chilli": "pimenta", "red chilli": "pimenta vermelha", "green chilli": "pimenta verde",
    "jalapeno": "jalapeño", "cucumber": "pepino", "lettuce": "alface", "cabbage": "repolho", "broccoli": "brócolis",
    "cauliflower": "couve-flor", "zucchini": "abobrinha", "courgettes": "abobrinhas", "courgette": "abobrinha",
    "aubergine": "berinjela", "eggplant": "berinjela", "pumpkin": "abóbora", "beans": "feijão", "kidney beans": "feijão vermelho",
    "black beans": "feijão-preto", "chickpeas": "grão-de-bico", "lentils": "lentilhas", "rice": "arroz",
    "basmati rice": "arroz basmati", "long grain rice": "arroz agulhinha", "pasta": "macarrão", "penne rigate": "penne",
    "penne": "penne", "spaghetti": "espaguete", "noodles": "macarrão oriental", "lasagne sheets": "massa de lasanha",
    "bread": "pão", "breadcrumbs": "farinha de rosca", "tortillas": "tortilhas", "oats": "aveia",
    # ---- temperos e ervas ----
    "salt": "sal", "sea salt": "sal grosso", "pepper": "pimenta-do-reino", "black pepper": "pimenta-do-reino",
    "mint": "hortelã", "basil": "manjericão", "basil leaves": "folhas de manjericão", "oregano": "orégano",
    "parsley": "salsinha", "thyme": "tomilho", "rosemary": "alecrim", "bay leaf": "folha de louro", "bay leaves": "folhas de louro",
    "coriander": "coentro", "coriander leaves": "folhas de coentro", "cilantro": "coentro", "dill": "endro",
    "ginger": "gengibre", "cinnamon": "canela", "cinnamon stick": "pau de canela", "nutmeg": "noz-moscada", "cloves": "cravos",
    "cumin": "cominho", "paprika": "páprica", "smoked paprika": "páprica defumada", "turmeric": "cúrcuma",
    "garam masala": "garam masala", "curry powder": "curry", "chilli powder": "pimenta em pó",
    "red chilli flakes": "pimenta calabresa", "chilli flakes": "pimenta calabresa", "italian seasoning": "tempero italiano",
    "vanilla extract": "essência de baunilha", "vanilla": "baunilha",
    # ---- despensa ----
    "olive oil": "azeite", "extra virgin olive oil": "azeite extravirgem", "vegetable oil": "óleo", "sunflower oil": "óleo de girassol",
    "oil": "óleo", "flour": "farinha de trigo", "plain flour": "farinha de trigo", "self-raising flour": "farinha com fermento",
    "cornstarch": "amido de milho", "cornflour": "amido de milho", "baking powder": "fermento químico",
    "baking soda": "bicarbonato de sódio", "bicarbonate of soda": "bicarbonato de sódio", "yeast": "fermento biológico",
    "cocoa powder": "cacau em pó", "cocoa": "cacau em pó", "chocolate": "chocolate", "dark chocolate": "chocolate amargo",
    "milk chocolate": "chocolate ao leite", "soy sauce": "shoyu", "vinegar": "vinagre", "white wine vinegar": "vinagre de vinho branco",
    "red wine vinegar": "vinagre de vinho tinto", "balsamic vinegar": "vinagre balsâmico", "mustard": "mostarda",
    "dijon mustard": "mostarda Dijon", "mayonnaise": "maionese", "ketchup": "ketchup", "peanut butter": "pasta de amendoim",
    "stock": "caldo", "chicken stock": "caldo de frango", "beef stock": "caldo de carne", "vegetable stock": "caldo de legumes",
    "almonds": "amêndoas", "walnuts": "nozes", "peanuts": "amendoins", "cashew nuts": "castanhas de caju",
    "puff pastry": "massa folhada", "shortcrust pastry": "massa podre", "gelatine": "gelatina", "jam": "geleia",
}


def traduzir(nome):
    """'Light rum' -> 'Rum branco'. Desconhecido fica como veio."""
    original = (nome or "").strip()
    chave = original.lower()
    pt = INGREDIENTES.get(chave)
    if pt is None and chave.endswith("s"):
        pt = INGREDIENTES.get(chave[:-1])
    if pt is None:
        return original
    return pt[0].upper() + pt[1:]
