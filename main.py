"""Chemistry Calculator: a Drafter website with a percent yield calculator,
equation library, reference tables, and a reactant mass calculator."""
from dataclasses import dataclass
from drafter import *

set_website_title("Chemistry Calculator")
set_site_information(
    author="Maya Lalani",
    description="A chemistry calculator with percent yield, equation balancing, "
                "reference tables, and a reactant mass calculator.",
    sources=["https://claude.ai/share/b7e1736d-2eae-4e7c-8e56-992901e4d860"],
    planning=["Copy of CS1 Final Project 1_ Design.pdf", "Copy of CS1 Final Project 0_ Pick a Problem (1).pdf"],
    links=["https://mlalani-08.github.io/chem-calculator-website/"],
)

# ---------------------------------------------------------------- constants
# Maps an unbalanced equation to its balanced version.
BALANCED_EQUATIONS: dict[str, str] = {
    "H2 + O2 -> H2O": "2 H2 + O2 -> 2 H2O",
    "N2 + H2 -> NH3": "N2 + 3 H2 -> 2 NH3",
    "CH4 + O2 -> CO2 + H2O": "CH4 + 2 O2 -> CO2 + 2 H2O",
    "Fe + O2 -> Fe2O3": "4 Fe + 3 O2 -> 2 Fe2O3",
    "Na + Cl2 -> NaCl": "2 Na + Cl2 -> 2 NaCl",
    "Mg + O2 -> MgO": "2 Mg + O2 -> 2 MgO",
}

# Reactants and products (with coefficients) of each balanced equation.
REACTIONS: dict[str, dict[str, dict[str, int]]] = {
    "2 H2 + O2 -> 2 H2O": {"reactants": {"H2": 2, "O2": 1}, "products": {"H2O": 2}},
    "N2 + 3 H2 -> 2 NH3": {"reactants": {"N2": 1, "H2": 3}, "products": {"NH3": 2}},
    "CH4 + 2 O2 -> CO2 + 2 H2O": {"reactants": {"CH4": 1, "O2": 2},
                                  "products": {"CO2": 1, "H2O": 2}},
    "4 Fe + 3 O2 -> 2 Fe2O3": {"reactants": {"Fe": 4, "O2": 3}, "products": {"Fe2O3": 2}},
    "2 Na + Cl2 -> 2 NaCl": {"reactants": {"Na": 2, "Cl2": 1}, "products": {"NaCl": 2}},
    "2 Mg + O2 -> 2 MgO": {"reactants": {"Mg": 2, "O2": 1}, "products": {"MgO": 2}},
}

# Molar masses in g/mol for every substance used in REACTIONS.
MOLAR_MASSES: dict[str, float] = {
    "H2": 2.02, "O2": 32.00, "H2O": 18.02, "N2": 28.02, "NH3": 17.04,
    "CH4": 16.05, "CO2": 44.01, "Fe": 55.85, "Fe2O3": 159.70,
    "Na": 22.99, "Cl2": 70.90, "NaCl": 58.44, "Mg": 24.31, "MgO": 40.31,
}

# (atomic number, symbol, name, atomic mass) for the first 36 elements.
ELEMENTS: list[tuple[int, str, str, float]] = [
    (1, "H", "Hydrogen", 1.008), (2, "He", "Helium", 4.003), (3, "Li", "Lithium", 6.94),
    (4, "Be", "Beryllium", 9.012), (5, "B", "Boron", 10.81), (6, "C", "Carbon", 12.011),
    (7, "N", "Nitrogen", 14.007), (8, "O", "Oxygen", 15.999), (9, "F", "Fluorine", 18.998),
    (10, "Ne", "Neon", 20.180), (11, "Na", "Sodium", 22.990), (12, "Mg", "Magnesium", 24.305),
    (13, "Al", "Aluminum", 26.982), (14, "Si", "Silicon", 28.085),
    (15, "P", "Phosphorus", 30.974), (16, "S", "Sulfur", 32.06), (17, "Cl", "Chlorine", 35.45),
    (18, "Ar", "Argon", 39.948), (19, "K", "Potassium", 39.098), (20, "Ca", "Calcium", 40.078),
    (21, "Sc", "Scandium", 44.956), (22, "Ti", "Titanium", 47.867),
    (23, "V", "Vanadium", 50.942), (24, "Cr", "Chromium", 51.996),
    (25, "Mn", "Manganese", 54.938), (26, "Fe", "Iron", 55.845), (27, "Co", "Cobalt", 58.933),
    (28, "Ni", "Nickel", 58.693), (29, "Cu", "Copper", 63.546), (30, "Zn", "Zinc", 65.38),
    (31, "Ga", "Gallium", 69.723), (32, "Ge", "Germanium", 72.630),
    (33, "As", "Arsenic", 74.922), (34, "Se", "Selenium", 78.971),
    (35, "Br", "Bromine", 79.904), (36, "Kr", "Krypton", 83.798),
]

# (name, formula, charge) for common polyatomic ions.
POLYATOMIC_IONS: list[tuple[str, str, str]] = [
    ("Ammonium", "NH4", "1+"), ("Hydroxide", "OH", "1-"), ("Nitrate", "NO3", "1-"),
    ("Acetate", "C2H3O2", "1-"), ("Bicarbonate", "HCO3", "1-"),
    ("Permanganate", "MnO4", "1-"), ("Chlorate", "ClO3", "1-"), ("Cyanide", "CN", "1-"),
    ("Carbonate", "CO3", "2-"), ("Sulfate", "SO4", "2-"), ("Sulfite", "SO3", "2-"),
    ("Chromate", "CrO4", "2-"), ("Dichromate", "Cr2O7", "2-"), ("Phosphate", "PO4", "3-"),
]

# Metals from most reactive to least reactive.
ACTIVITY_SERIES: list[str] = [
    "Li", "K", "Ba", "Sr", "Ca", "Na", "Mg", "Al", "Mn", "Zn", "Cr", "Fe",
    "Cd", "Co", "Ni", "Sn", "Pb", "H", "Cu", "Ag", "Hg", "Pt", "Au",
]


# --------------------------------------------------------------- dataclasses
@dataclass
class Substance:
    """One reactant in a balanced equation and the mass of it needed."""
    formula: str
    coefficient: int
    mass_needed: float


@dataclass
class State:
    """Everything the website remembers between pages."""
    selected_equation: str
    balanced_result: str
    theoretical_yield: float
    actual_yield: float
    percent_yield: float
    yield_message: str
    selected_reaction: str
    error_message: str
    reactants: list[Substance]


# ------------------------------------------------------------------- helpers
def is_positive_number(text: str) -> bool:
    """Return True if text is a positive number like '12' or '3.5'."""
    # replace(".", "", 1) removes one decimal point so isdigit() can check the rest.
    cleaned = text.replace(".", "", 1)
    return cleaned.isdigit() and float(text) > 0


def calculate_percent_yield(theoretical: float, actual: float) -> float:
    """Return actual / theoretical * 100, rounded to 2 decimal places."""
    return round(actual / theoretical * 100, 2)


def calculate_mass_needed(grams_wanted: float, product_formula: str,
                          product_coefficient: int, reactant_formula: str,
                          reactant_coefficient: int) -> float:
    """Return the grams of reactant needed to make grams_wanted of product."""
    moles_product = grams_wanted / MOLAR_MASSES[product_formula]
    moles_reactant = moles_product * reactant_coefficient / product_coefficient
    return round(moles_reactant * MOLAR_MASSES[reactant_formula], 2)


def build_reactants(reaction: str, product: str, grams_wanted: float) -> list[Substance]:
    """Return a Substance for each reactant with its mass needed filled in."""
    reactant_list: list[Substance] = []
    product_coefficient = REACTIONS[reaction]["products"][product]
    for formula, coefficient in REACTIONS[reaction]["reactants"].items():
        mass = calculate_mass_needed(grams_wanted, product, product_coefficient,
                                     formula, coefficient)
        reactant_list.append(Substance(formula, coefficient, mass))
    return reactant_list


def navigation_bar() -> list:
    """Return the row of buttons shown at the top of every page."""
    return [
        Button("Home", index),
        Button("Percent Yield", percent_yield),
        Button("Balance Equations", balance),
        Button("Reactant Calculator", reactant_calc),
        Button("References", references),
    ]


# -------------------------------------------------------------------- routes
@route
def index(state: State) -> Page:
    """Home page describing the site."""
    return Page(state, navigation_bar() + [
        "Welcome to the Chemistry Calculator!",
        "Percent Yield: compare your actual and theoretical yield.",
        "Balance Equations: look up balanced versions of common equations.",
        "Reactant Calculator: find how much of each reactant you need.",
        "References: periodic table, polyatomic ions, and activity series.",
    ])


@route
def percent_yield(state: State) -> Page:
    """Percent yield input page."""
    return Page(state, navigation_bar() + [
        "Percent Yield Calculator",
        "Theoretical yield (g):",
        TextBox("theoretical", ""),
        "Actual yield (g):",
        TextBox("actual", ""),
        Button("Calculate", show_percent_yield),
        state.yield_message,
    ])


@route
def show_percent_yield(state: State, theoretical: str, actual: str) -> Page:
    """Validate the yields, then store and display the percent yield."""
    if not is_positive_number(theoretical) or not is_positive_number(actual):
        state.yield_message = "Please enter positive numbers for both yields."
        return percent_yield(state)
    state.theoretical_yield = float(theoretical)
    state.actual_yield = float(actual)
    state.percent_yield = calculate_percent_yield(state.theoretical_yield,
                                                  state.actual_yield)
    state.yield_message = "Percent yield: " + str(state.percent_yield) + "%"
    if state.percent_yield > 100:
        state.yield_message += " (over 100%: check for impurities or wet product)"
    return percent_yield(state)


@route
def balance(state: State) -> Page:
    """Equation chooser page."""
    return Page(state, navigation_bar() + [
        "Choose an equation to balance:",
        SelectBox("chosen", list(BALANCED_EQUATIONS.keys()), state.selected_equation),
        Button("Balance it", show_balanced),
        state.balanced_result,
    ])


@route
def show_balanced(state: State, chosen: str) -> Page:
    """Look up and store the balanced version of the chosen equation."""

    if chosen in BALANCED_EQUATIONS:
        state.selected_equation = chosen
        state.balanced_result = "Balanced: " + BALANCED_EQUATIONS[chosen]
    else:
        state.balanced_result = "That equation is not in the library."
    return balance(state)


@route
def reactant_calc(state: State) -> Page:
    """Step 1 of the reactant calculator: choose a reaction."""
    return Page(state, navigation_bar() + [
        "Choose a reaction:",
        SelectBox("chosen", list(REACTIONS.keys()), state.selected_reaction),
        Button("Next", pick_product),
    ])


@route
def pick_product(state: State, chosen: str) -> Page:
    """Step 2: choose the product and how many grams are wanted."""
    state.selected_reaction = chosen
    product_options = list(REACTIONS[chosen]["products"].keys())
    return Page(state, navigation_bar() + [
        "Reaction: " + chosen,
        state.error_message,
        "Which product do you want?",
        SelectBox("product", product_options, product_options[0]),
        "How many grams of it?",
        TextBox("grams", ""),
        Button("Calculate", show_reactant_results),
    ])


@route
def show_reactant_results(state: State, product: str, grams: str) -> Page:
    """Calculate and display the mass of each reactant needed."""
    if not is_positive_number(grams):
        state.error_message = "Please enter a positive number of grams."
        return pick_product(state, state.selected_reaction)
    state.error_message = ""
    state.reactants = build_reactants(state.selected_reaction, product, float(grams))
    content = navigation_bar() + ["To make " + grams + " g of " + product + " you need:"]
    for reactant in state.reactants:
        content.append(reactant.formula + ": " + str(reactant.mass_needed) + " g")
    content.append(Button("Try another", reactant_calc))
    return Page(state, content)


@route
def references(state: State) -> Page:
    """Reference page with the periodic table, polyatomic ions, and activity series."""
    element_rows = [["Number", "Symbol", "Name", "Atomic Mass"]]
    for number, symbol, name, mass in ELEMENTS:
        element_rows.append([str(number), symbol, name, str(mass)])
    ion_rows = [["Name", "Formula", "Charge"]]
    for name, formula, charge in POLYATOMIC_IONS:
        ion_rows.append([name, formula, charge])
    return Page(state, navigation_bar() + [
        "Periodic Table (elements 1-36)",
        Table(element_rows),
        "Common Polyatomic Ions",
        Table(ion_rows),
        "Activity Series (most reactive to least reactive)",
        " > ".join(ACTIVITY_SERIES),
    ])


start_server(State("H2 + O2 -> H2O", "", 0.0, 0.0, 0.0, "",
                   "2 H2 + O2 -> 2 H2O", "", []))
from bakery import assert_equal


def make_test_state() -> State:
    """Return a fresh State for use in unit tests."""
    return State("H2 + O2 -> H2O", "", 0.0, 0.0, 0.0, "", "2 H2 + O2 -> 2 H2O", "", [])


# ---- helper functions
assert_equal(is_positive_number("12"), True)
assert_equal(is_positive_number("3.5"), True)
assert_equal(is_positive_number("0"), False)
assert_equal(is_positive_number("abc"), False)
assert_equal(is_positive_number("-4"), False)
assert_equal(calculate_percent_yield(10.0, 8.0), 80.0)
assert_equal(calculate_mass_needed(18.02, "H2O", 2, "H2", 2), 2.02)
assert_equal(calculate_mass_needed(18.02, "H2O", 2, "O2", 1), 16.0)
assert_equal(build_reactants("2 H2 + O2 -> 2 H2O", "H2O", 18.02),
             [Substance("H2", 2, 2.02), Substance("O2", 1, 16.0)])
assert_equal(len(navigation_bar()), 5)

# ---- routes that just display a page: the state should come back unchanged
assert_equal(index(make_test_state()).state, make_test_state())
assert_equal(percent_yield(make_test_state()).state, make_test_state())
assert_equal(balance(make_test_state()).state, make_test_state())
assert_equal(reactant_calc(make_test_state()).state, make_test_state())
assert_equal(references(make_test_state()).state, make_test_state())

# ---- show_percent_yield
assert_equal(show_percent_yield(make_test_state(), "10", "8").state.percent_yield, 80.0)
assert_equal(show_percent_yield(make_test_state(), "10", "8").state.yield_message,
             "Percent yield: 80.0%")
assert_equal(show_percent_yield(make_test_state(), "10", "12").state.yield_message,
             "Percent yield: 120.0% (over 100%: check for impurities or wet product)")
assert_equal(show_percent_yield(make_test_state(), "abc", "8").state.yield_message,
             "Please enter positive numbers for both yields.")

# ---- show_balanced
assert_equal(show_balanced(make_test_state(), "H2 + O2 -> H2O").state.balanced_result,
             "Balanced: 2 H2 + O2 -> 2 H2O")
assert_equal(show_balanced(make_test_state(), "H2 + O2 -> H2O").state.selected_equation,
             "H2 + O2 -> H2O")
assert_equal(show_balanced(make_test_state(), "not a real equation").state.balanced_result,
             "That equation is not in the library.")

# ---- pick_product
assert_equal(pick_product(make_test_state(), "N2 + 3 H2 -> 2 NH3").state.selected_reaction,
             "N2 + 3 H2 -> 2 NH3")

# ---- show_reactant_results
assert_equal(show_reactant_results(make_test_state(), "H2O", "18.02").state.reactants,
             [Substance("H2", 2, 2.02), Substance("O2", 1, 16.0)])
assert_equal(show_reactant_results(make_test_state(), "H2O", "18.02").state.error_message,
             "")
assert_equal(show_reactant_results(make_test_state(), "H2O", "-5").state.error_message,
             "Please enter a positive number of grams.")


