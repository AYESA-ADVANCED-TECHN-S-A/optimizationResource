def get_learning_rate(optimizer):
    """
    Get the learning rate.
    """
    for param_group in optimizer.param_groups:
        return param_group['lr']
