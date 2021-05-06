import cvxopt


def lp_example():
    """
    Linear Program example.

    min          8.3 * x_1 + 5.2 * x_2
    subject to:     - x_1 + x_2 <= 3.0
                  x_1 + 2 * x_2 >= 1.0
    """
    objective_fun = cvxopt.matrix([8.3, 5.2])
    coeff_constraint = cvxopt.matrix([[-1.0, -1.0], [1.0, -2.0]])
    limit_constraint = cvxopt.matrix([3.0, 1.0])
    sol = cvxopt.solvers.lp(objective_fun, coeff_constraint, limit_constraint)
    print('Solution is: x1 =', sol['x'][0], ', x2 =', sol['x'][1])


def qp_example():
    """
    Quadratic Program example.
    minimize    (1/2)*x'*Q*x + p'*x
        subject to  G*x <= h
                    A*x = b.

    In our case:
    minimize x_1**2 + 3 * x_2**2 - x_1 - x_2
        subject to  x_1 >= 0
                    x_2 >= 0
                    x_1 + x_2 = 1
    """
    Q = 2 * cvxopt.matrix([[1, .5], [-0.5, 3]])
    p = cvxopt.matrix([-1.0, -1.0])
    G = cvxopt.matrix([[-1.0, 0.0], [0.0, -1.0]])
    h = cvxopt.matrix([0.0, 0.0])
    A = cvxopt.matrix([1.0, 1.0], (1, 2))
    b = cvxopt.matrix(1.0)
    sol = cvxopt.solvers.qp(Q, p, G, h, A, b)
    print('Solution is: x1 =', sol['x'][0], ', x2 =', sol['x'][1])


if __name__ == '__main__':
    lp_example()
    print()
    qp_example()
