printed = True

class FeatureExtractor(object): 
    """ Basic feature extractor for transition-based parser. """


    @staticmethod
    def _check_informative(feat, underscore_is_informative=False):
        """
        Check whether a feature is informative
        """

        if feat is None:
            return False
        if feat == "":
            return False
        if not underscore_is_informative and feat == "_":
            return False
        return True


    @staticmethod
    def find_left_right_dependencies(idx, arcs):
        """
        Returns the left-most and right-most dependency relation for idx if present.
        arcs: list of (head, rel, dep)
        """
        left_most = 10**6
        right_most = -1
        dep_left_most = ""
        dep_right_most = ""
        for wi, r, wj in arcs:
            if wi == idx:
                if (wj > wi) and (wj > right_most):
                    right_most = wj
                    dep_right_most = r
                if (wj < wi) and (wj < left_most):
                    left_most = wj
                    dep_left_most = r
        return dep_left_most, dep_right_most


    @staticmethod
    def extract_features(tokens, buffer, stack, arcs):
        """
        This function returns a list of string features for the classifier

        :param tokens: nodes in the dependency graph
        :param stack: partially processed words
        :param buffer: remaining input words
        :param arcs: partially built dependency tree

        :return: list(str)
        """

        """
        Think of some of your own features here! Some standard features are
        described in Table 3.2 on page 31 of Dependency Parsing by Kubler,
        McDonald, and Nivre

        [http://books.google.com/books/about/Dependency_Parsing.html?id=k3iiup7HB9UC]
        """
       
        result = []

        # Basic State Identifiers
        s0 = stack[-1] if stack else None
        s1 = stack[-2] if len(stack) > 1 else None
        b0 = buffer[0] if buffer else None
        b1 = buffer[1] if len(buffer) > 1 else None
        b2 = buffer[2] if len(buffer) > 2 else None

        nodes = {
            "s0": tokens[s0] if s0 is not None else None,
            "s1": tokens[s1] if s1 is not None else None,
            "b0": tokens[b0] if b0 is not None else None,
            "b1": tokens[b1] if b1 is not None else None,
            "b2": tokens[b2] if b2 is not None else None,
        }

        global printed
        if not printed:
            print("This is not a very good feature extractor!")
            printed = True

        # FEATURE TYPE: Lexical, POS, & Suffixes (Morphology)
        for key, node in nodes.items():
            if node:
                word = node.get("word")
                pos = node.get("postag")
                feats = node.get("feats")

                if FeatureExtractor._check_informative(feats):
                    result.append(f"{key}_feats_{feats}")

                if FeatureExtractor._check_informative(word):
                    result.append(f"{key}_word_{word}")

                    if len(word) > 3:
                        result.append(f"{key}_suffix_{word[-3:]}")

                if FeatureExtractor._check_informative(pos):
                    result.append(f"{key}_pos_{pos}")

        # FEATURE TYPE: Mixed Bigrams (Word + POS)
        if nodes["s0"] and nodes["b0"]:
            s0_p = nodes["s0"].get("postag", "_")
            b0_p = nodes["b0"].get("postag", "_")
            s0_w = nodes["s0"].get("word", "_")
            b0_w = nodes["b0"].get("word", "_")
            
            result.append(f"s0p_b0p_{s0_p}_{b0_p}")
            result.append(f"s0w_b0p_{s0_w}_{b0_p}")
            result.append(f"s0p_b0w_{s0_p}_{b0_w}")

        if nodes["b0"] and nodes["b1"]and nodes["b2"]:
            p0 = nodes["b0"].get("postag", "_")
            p1 = nodes["b1"].get("postag", "_")
            p2 = nodes["b2"].get("postag", "_")
            result.append(f"b012_pos_{p0}_{p1}_{p2}")

        # FEATURE TYPE: Distance
        if s0 is not None and b0 is not None:
            dist = abs(s0 - b0)
            dist_bin = "adj" if dist == 1 else "near" if dist <= 3 else "far"
            result.append(f"dist_bin_{dist_bin}")

        # FEATURE TYPE: Dependency Valency & Labels
        if s0 is not None:
            num_deps = len([1 for wi, r, wj in arcs if wi == s0])
            result.append(f"s0_valency_{num_deps}")

            l_rel, r_rel = FeatureExtractor.find_left_right_dependencies(s0, arcs)
            if FeatureExtractor._check_informative(l_rel):
                result.append(f"s0_lrel_{l_rel}")
            if FeatureExtractor._check_informative(r_rel):
                result.append(f"s0_rrel_{r_rel}")

        # if stack:
        #     stk0 = tokens[stack[-1]]
        #     if FeatureExtractor._check_informative(stk0.get("word"), True):
        #         result.append("STK_0_WORD_" + stk0["word"])

        # if stack:
        #     result.append("STK_SIZE_" + str(len(stack)))

        return sorted(list(set(result)))
    