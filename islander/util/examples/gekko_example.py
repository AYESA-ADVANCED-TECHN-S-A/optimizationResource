from gekko import GEKKO


def mip_example(w: int = 504,
                h: int = 378,
                N: int = 100):
    """
    Optimization function from convolutional neural networks,
    to find the kernel size that W'*H'*1 = W*H*N.
    """
    # Initialize Model
    m = GEKKO(remote=False)

    # initialize variables
    w_1, h_1, N_1, k_w, k_h, k_N = [m.Var(lb=1, ub=i, integer=True)
                                    for i in [w, h, N] * 2]

    # initial values
    w_1.value: int = w
    h_1.value: int = h
    N_1.value: int = N
    k_w.value: int = 1
    k_h.value: int = 1
    k_N.value: int = 1

    # Equations
    m.Equation(w_1 * h_1 * N_1 == w * h)  # Kernel volume same as image
    m.Equation(w_1 == w - k_w + 1)
    m.Equation(h_1 == h - k_h + 1)
    m.Equation(N_1 == N - k_N + 1)
    # m.Equation(w_1 * h_1 <= w * h)
    # Additional, the 2D projection of the cube is not bigger than 2D image

    # Objective
    m.Obj((w_1 + h_1 + N_1))

    # optional solver settings with APOPT
    m.solver_options = [
        'minlp_maximum_iterations 50000', \
        # minlp iterations with integer solution
        'minlp_max_iter_with_int_sol 1000', \
        # treat minlp as nlp
        'minlp_as_nlp 0', \
        # nlp sub-problem max iterations
        'nlp_maximum_iterations 1000', \
        # 1 = depth first, 2 = breadth first
        'minlp_branch_method 1', \
        # maximum deviation from whole number
        'minlp_integer_tol 0.005', \
        # covergence tolerance
        'minlp_gap_tol 0.0001'
    ]
    m.options.SOLVER = 1  # APOPT is an MINLP solver

    # Solve simulation
    m.solve(disp=False)

    # #Results
    print('Results from MIP optimization:')
    print('w_1 =', w_1.value[0])
    print('h_1 =', h_1.value[0])
    print('N_1 =', N_1.value[0])
    print('k_w =', k_w.value[0])
    print('k_h =', k_h.value[0])
    print('k_N =', k_N.value[0])


if __name__ == '__main__':
    mip_example()
