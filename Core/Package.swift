// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "NorthfishCore",
    platforms: [.iOS(.v15), .macOS(.v12)],
    products: [.library(name: "NorthfishCore", targets: ["NorthfishCore"])],
    targets: [
        .target(name: "NorthfishCore", resources: [.copy("Smart.rules")]),
        .testTarget(name: "NorthfishCoreTests", dependencies: ["NorthfishCore"])
    ]
)
