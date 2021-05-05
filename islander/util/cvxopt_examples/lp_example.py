import cvxopt


def lp_example():
    """
    Linear Programing example.

    min          8.3 * x_1 + 5.2 * x_2
    subject to:
    """
    objective_fun = cvxopt.matrix([8.3, 5.2])
    A = cvxopt.matrix([[-1.0, -1.0, 0.0, 1.0], [1.0, -1.0, -1.0, -2.0]])
    b = cvxopt.matrix([1.0, -2.0, 0.0, 4.0])
    sol = cvxopt.solvers.lp(objective_fun, A, b)
    print('Solution is: x1 =', sol['x'][0], ', x2 =', sol['x'][1])


if __name__ == '__main__':
    lp_example()
