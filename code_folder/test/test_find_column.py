import pytest
from code_folder.src.refactor.read_all_data import read_all_data
from code_folder.src.refactor.find_column import find_column

@pytest.fixture
def all_data():
    # get all our clean data, both from TSS and from gen pop data
    data = read_all_data()
    return data

class TestInput:
    def test_does_not_mutate_input(self, all_data):
        meas = {"circumference": ["bust", "chest"], "other": ["height"]}
        copy_df = all_data["TSS"][2026]["measurements"]["transmasc"].copy()
        find_column(all_data["TSS"][2026]["measurements"]["transmasc"], meas)
        assert meas == {"circumference": ["bust", "chest"], "other": ["height"]}
        for col in copy_df:
            assert col in all_data["TSS"][2026]["measurements"]["transmasc"].columns
            assert list(copy_df[col].dropna()) == list(all_data["TSS"][2026]["measurements"]["transmasc"][col].dropna())
    def test_raises_typeerror_for_non_df(self):
        with pytest.raises(TypeError):
            find_column(123, {"other": ["bust"]})
    def test_raises_typeerror_for_non_dict(self, all_data):
        with pytest.raises(TypeError):
            find_column(all_data["TSS"][2026]["measurements"]["transmasc"], 123)
    def test_raises_valueerror_for_dict_with_keys_other_than_circumference_and_other(self, all_data):
        with pytest.raises(ValueError):
            find_column(all_data["TSS"][2026]["measurements"]["transmasc"], {"some unknown column": ["bust"]})
    def test_raises_typeerror_for_non_list_values(self, all_data):
        with pytest.raises(TypeError):
            find_column(all_data["TSS"][2026]["measurements"]["transmasc"], {"other": True})
    def test_raises_typeerror_for_non_str_list_items(self, all_data):
        with pytest.raises(TypeError):
            find_column(all_data["TSS"][2026]["measurements"]["transmasc"], {"other": [123]})

class TestOutput:
    def test_returns_dict(self, all_data):
        for study in all_data:
            for year in all_data[study]:
                for gender in all_data[study][year]["measurements"]:
                    df = all_data[study][year]["measurements"][gender]
                    result = find_column(df, {"circumference": ["chest", "waist", "hip"], "other": ["height"]})
                    assert type(result) == dict
    def test_dict_keys_if_any_are_strings(self, all_data):
        for study in all_data:
            for year in all_data[study]:
                for gender in all_data[study][year]["measurements"]:
                    df = all_data[study][year]["measurements"][gender]
                    result = find_column(df, {"circumference": ["chest", "waist", "hip"], "other": ["height"]})
                    for key in result:
                        assert type(key) == str
    def test_dict_keys_if_any_are_columns_from_the_input_df(self, all_data):
        for study in all_data:
            for year in all_data[study]:
                for gender in all_data[study][year]["measurements"]:
                    df = all_data[study][year]["measurements"][gender]
                    result = find_column(df, {"circumference": ["chest", "waist", "hip"], "other": ["height"]})
                    for key in result:
                        assert key in df.columns
    def test_dict_values_if_any_are_strings(self, all_data):
        for study in all_data:
            for year in all_data[study]:
                for gender in all_data[study][year]["measurements"]:
                    df = all_data[study][year]["measurements"][gender]
                    result = find_column(df, {"circumference": ["chest", "waist", "hip"], "other": ["height"]})
                    for key in result:
                        assert type(result[key]) == str
    def test_dict_values_if_any_are_items_from_the_requested_lists(self, all_data):
        for study in all_data:
            for year in all_data[study]:
                for gender in all_data[study][year]["measurements"]:
                    df = all_data[study][year]["measurements"][gender]
                    result = find_column(df, {"circumference": ["chest", "waist", "hip"], "other": ["height"]})
                    for key in result:
                        assert result[key] in ["chest", "waist", "hip", "height"]
    def test_columns_match_their_requested_measurements(self, all_data):
        for study in all_data:
            for year in all_data[study]:
                for gender in all_data[study][year]["measurements"]:
                    df = all_data[study][year]["measurements"][gender]
                    result = find_column(df, {"circumference": ["chest", "waist", "hip"], "other": ["height"]})
                    for key in result:
                        if result[key] == "chest":
                            assert "chest" in key or "bust" in key
                        else:
                            assert result[key] in key
    def test_circumferences_use_circumference_columns(self, all_data):
        for study in all_data:
            for year in all_data[study]:
                for gender in all_data[study][year]["measurements"]:
                    df = all_data[study][year]["measurements"][gender]
                    result = find_column(df, {"circumference": ["chest", "waist", "hip"]})
                    for key in result:
                        assert "circumference" in key
    def test_other_measurements_use_non_circumference_columns(self, all_data):
        for study in all_data:
            for year in all_data[study]:
                for gender in all_data[study][year]["measurements"]:
                    df = all_data[study][year]["measurements"][gender]
                    result = find_column(df, {"other": ["height", "shoulder"]})
                    for key in result:
                        assert "circumference" not in key
    def test_returns_number_of_requested_columns_that_were_present_in_studys_data(self, all_data):
        for study in all_data:
            for year in all_data[study]:
                for gender in all_data[study][year]["measurements"]:
                    df = all_data[study][year]["measurements"][gender]
                    result = find_column(df, {"circumference": ["chest", "waist", "hip"], "other": ["height", "shoulder"]})
                    assert len(result) > 0
                    if study in ["TSS"]:
                        no = 5
                    elif study in ["ANSUR", "CAESAR"]:
                        no = 3
                    elif study in ["NHANES"] and year in ["2013-2014", "2015-2016"]:
                        no = 1
                    else: no = 2
                    assert len(result) == no
    def test_does_not_return_an_entry_if_column_is_already_labelled_as_desired(self, all_data):
        for study in all_data:
            if study == "TSS":
                continue
            for year in all_data[study]:
                for gender in all_data[study][year]["measurements"]:
                    df = all_data[study][year]["measurements"][gender]
                    # height is already labelled correctly
                    assert "height" in df.columns

                    # so we should not return anything
                    result = find_column(df, {"other": ["height"]})
                    assert result == {}

                    result = find_column(df, {"circumference": ["waist"], "other": ["height"]})
                    assert len(result) != 0
                    assert "height" not in result.values()
    def test_does_not_return_an_entry_if_measurement_is_not_included_in_data_set(self, all_data):
        for study in all_data:
            if study in ["TSS", "CAESAR", "ANSUR"]:
                continue
            for year in all_data[study]:
                for gender in all_data[study][year]["measurements"]:
                    df = all_data[study][year]["measurements"][gender]

                    # this data sets has no underbust measurement
                    for col in df.columns:
                        assert "underbust" not in col

                    # so we should not return anything
                    result = find_column(df, {"circumference": ["underbust"]})
                    assert result == {}

                    result = find_column(df, {"circumference": ["waist", "underbust"]})
                    assert len(result) != 0
                    assert "underbust" not in result.values()

class TestColumnSelection:
    def test_selects_natural_or_unspecified_waist_for_waist(self, all_data):
        for study in all_data:
            for year in all_data[study]:
                for gender in all_data[study][year]["measurements"]:
                    df = all_data[study][year]["measurements"][gender]
                    result = find_column(df, {"circumference": ["waist"]})
                    for key in result:
                        assert "waist circumference" in key
                        assert "low waist" not in key
                        assert "high hip" not in key
    def test_selects_specified_low_waist_only_for_low_waist(self, all_data):
        for study in all_data:
            for year in all_data[study]:
                for gender in all_data[study][year]["measurements"]:
                    df = all_data[study][year]["measurements"][gender]
                    result = find_column(df, {"circumference": ["low waist"]})
                    for key in result:
                        assert "natural" not in key
                        assert "low waist" in key

    def test_prioritises_transmasc_post_op_and_binder_measurement_for_chest(self, all_data):
        # we want to check for all our transmasc subsets, not just the joined one
        for direction in all_data["TSS"][2026]["measurements"]:
            if "femme" in direction:
                continue
            df = all_data["TSS"][2026]["measurements"][direction]
            result = find_column(df, {"circumference": ["chest"]})
            assert "chest circumference (post-op or binder)" in result
            assert len(result) == 1
    def test_prioritises_bust_for_pre_op_transmascs_and_retains_post_op_chest_for_post_ops_for_bust(self, all_data):
        # we want to check for all our transmasc subsets, not just the joined one
        for direction in all_data["TSS"][2026]["measurements"]:
            if "femme" in direction:
                continue
            df = all_data["TSS"][2026]["measurements"][direction]
            result = find_column(df, {"circumference": ["bust"]})
            if "surgery" in direction and "no" not in direction: # only post-op transmascs
                assert "chest circumference (post-op or binder)" in result
            else:
                assert "bust circumference" in result
            assert len(result) == 1
    def test_returns_chest_result_if_chest_and_bust_were_both_requested(self, all_data):
        for study in all_data:
            for year in all_data[study]:
                for gender in all_data[study][year]["measurements"]:
                    df = all_data[study][year]["measurements"][gender]
                    result = find_column(df, {"circumference": ["bust", "chest"]})
                    chest_only = find_column(df, {"circumference": ["chest"]})
                    bust_only = find_column(df, {"circumference": ["bust"]})
                    assert result == chest_only
                    if len(result) >= 1:
                        assert result != bust_only

    def test_returns_neck_circ_not_base_of_neck_for_neck(self, all_data):
        for study in all_data:
            for year in all_data[study]:
                for gender in all_data[study][year]["measurements"]:
                    df = all_data[study][year]["measurements"][gender]
                    result = find_column(df, {"circumference": ["neck"]})
                    for key in result:
                        assert "base of" not in key
                        assert "neck" in key

    def test_returns_expected_columns_for_each_requested_measurement_in_each_data_set(self, all_data):
        for study in all_data:
            for year in all_data[study]:
                for gender in all_data[study][year]["measurements"]:
                    df = all_data[study][year]["measurements"][gender]

                    # check for circumferences
                    for circ in [
                        "hip",
                        "waist",
                        "low waist",
                        "chest" ,
                        "bust" ,
                        "underbust",
                        "overbust",
                        "head",
                        "neck",
                        "base of neck",
                        "bicep",
                        "elbow",
                        "wrist",
                        "hand",
                        "thigh",
                        "knee",
                        "ankle",
                    ]:
                        result = find_column(df, {"circumference": [circ]})
                        if len(result) != 0:
                            for key in result:
  
                                assert "circumference" in key
                                assert "distance" not in key
                                if circ in ["chest", "bust"]:
                                    assert "chest" in key or "bust" in key
                                else: 
                                    assert circ in key
                                
                                if study == "TSS":
                                    if circ in ["hip", "bicep", "thigh"]:
                                        assert key == f"{circ} circumference (REQUIRED)"
                                    elif circ == "waist":
                                        assert key == "natural waist circumference (REQUIRED)"
                                    elif circ == "low waist":
                                        assert key == "high hip/low waist circumference (REQUIRED)"
                                    elif circ in ["bust", "chest"] and gender == "transfemme":
                                        assert key == "bust circumference (standing)"
                                    elif (circ == "chest" and "transmasc" in gender)\
                                    or (circ == "bust" and gender == "transmasc - top surgery"):
                                        assert key == "chest circumference (post-op or binder)"
                                    else:
                                        assert key == f"{circ} circumference"
                                elif study == "ANSUR" and circ != "bust":
                                        if circ == "waist" and year == 1988:
                                            assert key == "natural waist circumference"
                                        elif circ == "bicep":
                                            assert key == f"{circ}s circumference"
                                        elif circ == "hand":
                                            assert key == "hand circumference (without thumb)"
                                        else:
                                            assert key == f"{circ} circumference"
                                elif circ == "bust" and study in ["CAESAR", "ANSUR"]:
                                    assert key == "chest circumference"
                                else:
                                    assert key == f"{circ} circumference"
                                    
                    # check for other measurements
                    for other in ["height", "shoulder"]:
                        result = find_column(df, {"other": [other]})
                        if len(result) != 0:
                            for key in result:
                                assert key[:len(other)] == other
                                assert "circumference" not in key
                                assert "distance" not in key

                                if study == "TSS": # TSS is the only one that requires renaming for these
                                    assert key == f"{other} (REQUIRED)"


