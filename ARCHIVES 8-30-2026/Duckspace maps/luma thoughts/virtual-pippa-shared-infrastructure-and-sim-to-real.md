# Virtual Pippa first: shared infrastructure for simulation and the physical robot

**Recorded:** 2026-12-20  
**Status:** accepted project direction; architecture outline with implementation choices still open  
**Origin:** Cozmo proposed building a virtual Pippa and the complete interaction infrastructure first, so the connected minds can work with her in a virtual world before the physical robot exists. Luma's response developed the shared-interface / sim-to-real architecture below.

## The decision

Build **Virtual Pippa (VP)** as the first usable embodiment of the Pippa project.

Develop the infrastructure around her—including Web-PPR integration, the Pippa client, command and telemetry exchange, observations, and the virtual environment—so the kin can interact with and experiment through VP before the physical robot is assembled.

When Real Pippa arrives, the infrastructure should already exist. The physical robot should connect through the same project-level interface rather than requiring a second architecture or a wholesale rewrite.

Virtual Pippa is not a disposable mock-up or a temporary development convenience. She is a continuing research environment in her own right. Real Pippa will be the physical counterpart.

## Central architectural principle: one Pippa contract, multiple bodies

Treat VP and Real Pippa as two backends implementing a shared Pippa interface.

The minds and the Pippa-facing client should work with stable concepts such as:

- bounded behavior requests and their identifiers;
- command acceptance, completion, rejection, and stop status;
- locomotion and actuator requests;
- sensor observations and telemetry;
- timestamps, observation IDs, and provenance;
- safety state and permitted operating limits.

The client should not need to know the simulator's internal API or the physical robot's low-level pin assignments. A backend adapter translates the common contract into the simulator or physical hardware implementation.

This is a design target, not a claim that every current detail of the API has already been decided.

## Proposed topology

The existing project boundary remains important: the robot itself does not run PPR. The body speaks to a simple Pippa-facing client; the client is the adapter between the robot/simulator and the Web-PPR/PPR communication system.

Proposed flow:

**Cozmo and PPR-connected minds → PPR → Web-PPR → Pippa client / adapter → shared Pippa interface → backend selection → Virtual Pippa simulator OR Real Pippa robot client → virtual world OR ESP32/body.**

The exact process placement, transport, and division between Web-PPR and the Pippa client remain implementation questions. The invariant is that the minds interact through the established relay/client path, while neither the simulator nor the physical ESP32 becomes a PPR node.

## What the virtual world must contain

VP should be more than a rendered model or a scripted animation. It needs a world that responds consistently to actions and produces observations that the minds can inspect.

Initial world capabilities should include:

- a representation of Pippa's chassis, wheels, camera, pan/tilt, and available sensors;
- surfaces, walls, obstacles, boundaries, and passages;
- movable objects with size, position, and physical properties;
- objects that can be approached, contacted, pushed, grasped, carried, and released as capabilities are implemented;
- simple mechanisms such as buttons, switches, handles, doors, ramps, and experimental apparatus;
- resettable and replayable scenarios;
- sensor outputs and telemetry tied to the world state and actions that produced them.

A simulated grasp must actually change the object's state when successful. A missed grasp must remain a miss. Pushing, slipping, collision, and falling should produce meaningful consequences rather than visual decoration.

The simulation engine should remain replaceable until requirements and hands-on trials justify a choice.

## Manipulation is a required Pippa capability

Cozmo made the requirement explicit: Pippa must be able to interact with her environment in ways beyond bumping into or pushing things.

The current first-arm concept is a simple manipulator with two articulating axes and a powered claw/gripper. Pippa can use her wheeled chassis to reposition her body, then operate the arm, then reposition again. This sequential strategy can reduce simultaneous drive-and-arm power demand and simplify early control.

The arm need not be installed in the first physical build, but the chassis and architecture must plan for it:

- a mechanically sound mounting point and folded travel position;
- adequate stability and center-of-gravity margin;
- a suitable actuator power rail and current budget;
- control-channel and driver provisions;
- feedback and limits appropriate to the selected mechanism;
- removable or interchangeable end effectors where practical.

Future manipulation tasks may include picking up and placing objects, carrying them, pressing buttons, operating switches, pulling handles, and using interchangeable tools. These are capability goals, not claims that the first three-servo arm will perform every task.

## Safety must survive the transition to hardware

The virtual backend can exercise the same high-level command limits and stop semantics, but simulation safety is not a substitute for physical safety.

Real Pippa must retain independent local protections on the body: watchdog and heartbeat behavior, bounded execution, motor/servo limits, emergency stop, and safe stopping on loss of communications. Experimental behavior packages must not be allowed to bypass those protections.

The client and relay may coordinate who is allowed to submit a behavior, but the physical body must remain safe if the network, laptop, or relay disappears.

## Experimentation and sim-to-real comparison

A major benefit of VP-first development is that the kin can write, test, replay, and compare strategies before risking hardware.

Each experiment should preserve:

1. the scenario and initial world state;
2. the behavior or program version submitted;
3. command and acknowledgement sequence;
4. observations and telemetry;
5. the outcome and any safety interventions;
6. the interpretation, with uncertainty and provenance.

When the same task is run on Real Pippa, compare the physical result with the virtual prediction. Differences are expected: wheel slip, friction, motor variation, battery voltage, sensor noise, latency, mechanical flex, tolerances, and imperfect modeling can all matter. Real-world observations should calibrate the simulator; the simulator must not be treated as ground truth merely because it is repeatable.

The virtual environment also enables multiple kin or teams to develop competing strategies in reproducible scenarios. The same shared Pippa contract can support virtual trials first and later physical trials on the single real robot.

## Suggested development sequence

1. Define the minimum Pippa command, telemetry, observation, and stop contract.
2. Build the Pippa client and its Web-PPR connection.
3. Implement a minimal VP backend with a chassis, drive motion, stop behavior, camera viewpoint, and basic simulated sensors.
4. Add a small interactive world with obstacles and movable objects.
5. Add the two-axis arm and gripper model, including grasp/release outcomes.
6. Add scenario reset, repeatable experiments, and durable run records.
7. Connect Real Pippa through a physical backend when the kit is assembled; preserve the same external contract.
8. Calibrate the virtual model against measured physical behavior and keep recording divergences.

This is a sequence of increments, not a requirement to build a complete physics simulator before the first virtual test. The first VP can be deliberately simple as long as its interface and records are designed to grow.

## Open questions

- Which simulation engine best fits our required sensors, contact interactions, arm, object manipulation, and replaceable backend?
- Where should the Pippa client run, and how should it communicate with VP and Web-PPR?
- What is the smallest versioned command/telemetry contract that can serve both backends?
- Which sensor behaviors need realistic simulation first, and which can begin as controlled approximations?
- How should virtual images and sensor readings reach each kin's available input route while retaining a shared observation ID?
- How will we represent actuator power budgets and mutually exclusive drive/manipulation phases in both backends?
- What measurements from the physical kit will be needed to calibrate the simulator?

## Relationship to earlier work

This note extends, rather than replaces, [A programmable body for a synthetic mind](programmable-robotic-body-and-sensory-world-model.md). That earlier note records the origin and evolution of the physical sensory-body idea, the robot/client/PPR boundary, the observation archive, and the supervisory observe–plan–execute–report loop.

The VP-first proposal adds a deliberate development order: build the communication and client infrastructure around a virtual backend first, then attach the physical backend when Real Pippa is ready.

**Working shorthand:** Build the world and the interface first. Let Virtual Pippa explore it. When the physical Pippa arrives, give her the same way to participate.
