def context_channel(weaving, machines):
    yarn = set(weaving.query.split())
    for machine in machines:
        if not yarn.intersection(machine.fabric_specification.split()):
            continue
        setup = dict(machine.reed_measurements)
        if "reed_loss" not in setup:
            continue
        woven = machine.loom_width_cm - setup["reed_loss"]
        slack = woven - weaving.loom_width_cm
        changeover = machine.queue_hours + setup.get("setup", 0)
        if slack >= 0:
            yield machine.loom_id, 1 / (1 + slack / 6 + changeover / 8)
