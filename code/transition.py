# -*- coding: utf-8 -*-


class Transition(object):
    """
    This class defines a set of transitions which are applied to a
    configuration to get the next configuration.
    """

    # Define set of transitions
    LEFT_ARC = "LEFTARC"
    RIGHT_ARC = "RIGHTARC"
    SHIFT = "SHIFT"
    REDUCE = "REDUCE"

    def __init__(self):
        raise ValueError("Do not construct this object!")

    @staticmethod
    def left_arc(conf, relation):
        """
            :param conf: is the current configuration
            :return : A new configuration or -1 if the pre-condition is not satisfied
        """

        if not conf.buffer or not conf.stack:
            return -1

        # Get top node s
        s = conf.stack[-1]

        # s cannot be root node
        if s == conf.stack[0]:
            return -1
        
        # s cannot have a head already
        for tup in conf.arcs:
            if s == tup[2]:
                return -1
        
        # Make the next word from buffer the head
        head = conf.buffer[0]

        # Remove s from stack and make it a dependent
        dependent = conf.stack.pop()

        # Add to arcs
        conf.arcs.append((head, relation, dependent))


        # raise NotImplementedError("Please implement left_arc!")

    @staticmethod
    def right_arc(conf, relation):
        """Add the arc (s, L, b) to A (arcs), and push b onto Σ.

        :param conf: is the current configuration
        :return : A new configuration or -1 if the pre-condition is not satisfied
        """
        if not conf.buffer or not conf.stack:
            return -1

        # You get this one for free! Use it as an example.

        s = conf.stack[-1]
        # pop the buffer
        b = conf.buffer.pop(0)
        conf.stack.append(b)
        conf.arcs.append((s, relation, b))

    @staticmethod
    def reduce(conf):
        """
        :param conf: is the current configuration
        :return : A new configuration or -1 if the pre-condition is not satisfied
        """

        if not conf.stack:
            return -1

        has_head = False

        for tup in conf.arcs:
            if conf.stack[-1] == tup[2]:
                has_head = True

        if not has_head:
            return -1
        
        # Pop from stack
        conf.stack.pop()
        # raise NotImplementedError("Please implement reduce!")

    @staticmethod
    def shift(conf):
        """
        :param conf: is the current configuration
        :return : A new configuration or -1 if the pre-condition is not satisfied
        """

        if not conf.buffer:
            return -1
        
        # Remove first word from buffer
        b = conf.buffer.pop(0)

        # Add word to stack
        conf.stack.append(b)

        # raise NotImplementedError("Please implement shift!")
