from app.services.shopping_list import build_shopping_list


def test_vorrat_wird_nur_einmal_abgezogen():
    # zwei Gerichte brauchen je 200 g Nudeln (Zutat 1), Vorrat 300 g -> 100 g auf die Liste
    liste = build_shopping_list({10: {1: 200}, 11: {1: 200}}, {1: 300})
    assert liste[1]["missing"] == 100
    assert liste[1]["sources"] == {10: 200, 11: 200}


def test_ausreichender_vorrat_steht_nicht_auf_der_liste():
    assert build_shopping_list({10: {1: 200}}, {1: 200}) == {}


def test_grundzutaten_werden_ausgelassen():
    assert build_shopping_list({10: {7: 2}}, {}, staple_ids={7}) == {}
    assert 7 in build_shopping_list({10: {7: 2}}, {}, staple_ids={7}, staples_always_available=False)
